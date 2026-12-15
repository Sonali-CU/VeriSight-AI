"""
CPU-Friendly Supervised Trainer & Unseen-Attack Evaluator for VeriSight AI Wav2Vec 2.0 Head
===========================================================================================
Extracts frozen torchaudio WAV2VEC2_BASE 1536-dim pooled embeddings (mean + std)
over stratified subsets of ASVspoof 2019 LA (train / dev / strictly held-out eval A07-A19),
caches embeddings for instant experimentation, trains the classification head,
and logs genuine dev & held-out eval accuracy, ROC-AUC, EER, and per-attack recall.
"""

from __future__ import annotations

import argparse
import json
import random
import time
from collections import defaultdict
from pathlib import Path

import numpy as np
import soundfile as sf
import torch
import torch.nn as nn
import torchaudio
from sklearn.metrics import accuracy_score, balanced_accuracy_score, f1_score, roc_auc_score, roc_curve
from torch.utils.data import DataLoader, TensorDataset

from backend.app.audio.wav2vec2_model import Wav2Vec2AudioDetector

PROJECT_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_LA_ROOT = Path(r"C:\Users\DELL\Downloads\LA\LA")
CACHE_PATH = PROJECT_ROOT / "models" / "audio" / "cache" / "w2v2_la_features.npz"
OUT_WEIGHTS = PROJECT_ROOT / "models" / "audio" / "verisight_wav2vec2_head.pth"
OUT_METRICS = PROJECT_ROOT / "models" / "audio" / "wav2vec2_eval_metrics.json"


def parse_protocol_stratified(
    proto_path: Path,
    flac_dir: Path,
    n_bonafide: int,
    n_spoof: int,
    seed: int = 42,
) -> list[dict]:
    """Stratified balanced sampling preserving speaker and attack diversity."""
    rng = random.Random(seed)
    bonafide_by_spk: dict[str, list[dict]] = defaultdict(list)
    spoof_by_atk: dict[str, list[dict]] = defaultdict(list)

    for line in proto_path.read_text(encoding="utf-8", errors="ignore").splitlines():
        parts = line.strip().split()
        if len(parts) < 5:
            continue
        spk, utt, _, atk, lbl = parts[0], parts[1], parts[2], parts[3], parts[4]
        fp = flac_dir / f"{utt}.flac"
        if not fp.exists():
            continue
        rec = {"speaker": spk, "utt_id": utt, "attack": atk, "label": 0 if lbl == "bonafide" else 1, "path": str(fp)}
        if lbl == "bonafide":
            bonafide_by_spk[spk].append(rec)
        else:
            spoof_by_atk[atk].append(rec)

    # Round-robin across speakers for bonafide
    for spk in bonafide_by_spk:
        rng.shuffle(bonafide_by_spk[spk])
    selected_bona: list[dict] = []
    spks = sorted(bonafide_by_spk.keys())
    rng.shuffle(spks)
    idx = 0
    while len(selected_bona) < n_bonafide and any(bonafide_by_spk.values()):
        s = spks[idx % len(spks)]
        if bonafide_by_spk[s]:
            selected_bona.append(bonafide_by_spk[s].pop())
        idx += 1

    # Equal quota per attack type for spoof
    atks = sorted(spoof_by_atk.keys())
    for a in atks:
        rng.shuffle(spoof_by_atk[a])
    selected_spoof: list[dict] = []
    a_idx = 0
    while len(selected_spoof) < n_spoof and any(spoof_by_atk.values()):
        a = atks[a_idx % len(atks)]
        if spoof_by_atk[a]:
            selected_spoof.append(spoof_by_atk[a].pop())
        a_idx += 1

    combined = selected_bona + selected_spoof
    rng.shuffle(combined)
    return combined


def load_active_waveform(path: str, target_sr: int = 16000, duration_sec: float = 3.0) -> np.ndarray:
    """Loads mono waveform resampled to 16kHz and crops/pads to active speech window."""
    audio, sr = sf.read(path, dtype="float32")
    if audio.ndim == 2:
        audio = audio.mean(axis=1)
    audio = np.nan_to_num(audio, copy=False)
    if sr != target_sr and len(audio) > 0:
        t = torchaudio.functional.resample(torch.from_numpy(audio), sr, target_sr).numpy()
        audio = t

    target_len = int(target_sr * duration_sec)
    if len(audio) < target_len:
        audio = np.pad(audio, (0, target_len - len(audio)))
    elif len(audio) > target_len:
        # Select highest-RMS window in 0.5s steps so leading silence never dominates
        best_start, best_e = 0, -1.0
        step = max(1, target_sr // 2)
        for s in range(0, len(audio) - target_len + 1, step):
            seg = audio[s : s + target_len]
            e = float(np.mean(seg * seg))
            if e > best_e:
                best_e = e
                best_start = s
        audio = audio[best_start : best_start + target_len]

    peak = float(np.max(np.abs(audio)))
    if peak > 1e-6:
        audio = audio / max(peak, 1.0)
    return audio.astype(np.float32)


def extract_w2v2_embeddings(records: list[dict], detector: Wav2Vec2AudioDetector, batch_size: int = 24, tag: str = "split"):
    """Extracts 1536-dim pooled Wav2Vec2 embeddings + vocoder smoothness stats."""
    waves = [load_active_waveform(r["path"]) for r in records]
    feats_list = []
    t0 = time.perf_counter()

    for i in range(0, len(waves), batch_size):
        batch = torch.from_numpy(np.stack(waves[i : i + batch_size])).to(detector.device)
        with torch.inference_mode():
            layer_feats, _ = detector.encoder.extract_features(batch)
            frames = layer_feats[-1]  # (B, T, 768)
            mean_p = frames.mean(dim=1)
            std_p = frames.std(dim=1)
            pooled = torch.cat([mean_p, std_p], dim=1).cpu().numpy()
            feats_list.append(pooled)
        done = min(i + batch_size, len(waves))
        if done % 120 == 0 or done == len(waves):
            print(f"  [{tag}] {done}/{len(waves)} extracted in {time.perf_counter() - t0:.1f}s", flush=True)

    X = np.concatenate(feats_list, axis=0).astype(np.float32)
    y = np.array([r["label"] for r in records], dtype=np.int64)
    attacks = np.array([r["attack"] for r in records])
    return X, y, attacks


def compute_metrics(y_true: np.ndarray, probs: np.ndarray, threshold: float | None = None) -> dict:
    """Computes balanced accuracy, ROC-AUC, EER, F1, and optimal/specified threshold."""
    fpr, tpr, thresholds = roc_curve(y_true, probs)
    fnr = 1.0 - tpr
    eer_idx = int(np.nanargmin(np.abs(fnr - fpr)))
    eer = float((fpr[eer_idx] + fnr[eer_idx]) / 2.0)

    if threshold is None:
        # Youden's J statistic for threshold selection on dev ONLY
        j_idx = int(np.argmax(tpr - fpr))
        threshold = float(thresholds[j_idx])

    preds = (probs >= threshold).astype(int)
    return {
        "threshold": round(float(threshold), 4),
        "accuracy": round(float(accuracy_score(y_true, preds)), 4),
        "balanced_accuracy": round(float(balanced_accuracy_score(y_true, preds)), 4),
        "f1_spoof": round(float(f1_score(y_true, preds, zero_division=0)), 4),
        "roc_auc": round(float(roc_auc_score(y_true, probs)), 4),
        "eer": round(eer, 4),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--la-root", type=Path, default=DEFAULT_LA_ROOT)
    parser.add_argument("--n-train", type=int, default=600)
    parser.add_argument("--n-dev", type=int, default=240)
    parser.add_argument("--n-eval", type=int, default=390)
    parser.add_argument("--epochs", type=int, default=45)
    parser.add_argument("--reuse-cache", action="store_true")
    args = parser.parse_args()

    CACHE_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_WEIGHTS.parent.mkdir(parents=True, exist_ok=True)

    torch.set_num_threads(4)

    if args.reuse_cache and CACHE_PATH.exists():
        print(f"Loading cached Wav2Vec2 embeddings from {CACHE_PATH}", flush=True)
        npz = np.load(CACHE_PATH, allow_pickle=True)
        X_tr, y_tr = npz["X_tr"], npz["y_tr"]
        X_dv, y_dv = npz["X_dv"], npz["y_dv"]
        X_ev, y_ev, atk_ev = npz["X_ev"], npz["y_ev"], npz["atk_ev"]
    else:
        print(f"Sampling balanced ASVspoof 2019 LA splits from {args.la_root}...", flush=True)
        proto_dir = args.la_root / "ASVspoof2019_LA_cm_protocols"
        tr_rec = parse_protocol_stratified(
            proto_dir / "ASVspoof2019.LA.cm.train.trn.txt",
            args.la_root / "ASVspoof2019_LA_train" / "flac",
            args.n_train // 2,
            args.n_train // 2,
            seed=42,
        )
        dv_rec = parse_protocol_stratified(
            proto_dir / "ASVspoof2019.LA.cm.dev.trl.txt",
            args.la_root / "ASVspoof2019_LA_dev" / "flac",
            args.n_dev // 2,
            args.n_dev // 2,
            seed=43,
        )
        ev_rec = parse_protocol_stratified(
            proto_dir / "ASVspoof2019.LA.cm.eval.trl.txt",
            args.la_root / "ASVspoof2019_LA_eval" / "flac",
            args.n_eval // 2,
            args.n_eval // 2,
            seed=44,
        )
        print(f"Counts -> train={len(tr_rec)}, dev={len(dv_rec)}, eval={len(ev_rec)}", flush=True)

        detector = Wav2Vec2AudioDetector()
        X_tr, y_tr, _ = extract_w2v2_embeddings(tr_rec, detector, tag="train")
        X_dv, y_dv, _ = extract_w2v2_embeddings(dv_rec, detector, tag="dev")
        X_ev, y_ev, atk_ev = extract_w2v2_embeddings(ev_rec, detector, tag="eval_unseen")

        np.savez_compressed(CACHE_PATH, X_tr=X_tr, y_tr=y_tr, X_dv=X_dv, y_dv=y_dv, X_ev=X_ev, y_ev=y_ev, atk_ev=atk_ev)
        print(f"Saved Wav2Vec2 feature cache to {CACHE_PATH}", flush=True)

    # Train classifier head matching Wav2Vec2AudioDetector.classifier exactly
    torch.manual_seed(42)
    classifier = nn.Sequential(
        nn.Linear(1536, 256),
        nn.LayerNorm(256),
        nn.ReLU(inplace=True),
        nn.Dropout(0.35),
        nn.Linear(256, 64),
        nn.ReLU(inplace=True),
        nn.Linear(64, 2),
    )

    tr_ds = TensorDataset(torch.from_numpy(X_tr), torch.from_numpy(y_tr))
    tr_loader = DataLoader(tr_ds, batch_size=32, shuffle=True)

    optimizer = torch.optim.AdamW(classifier.parameters(), lr=6e-4, weight_decay=2e-2)
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=args.epochs)
    criterion = nn.CrossEntropyLoss(label_smoothing=0.05)

    best_dev_auc = -1.0
    best_state = None
    best_epoch = 0

    for epoch in range(1, args.epochs + 1):
        classifier.train()
        total_loss = 0.0
        for bx, by in tr_loader:
            # Mild Gaussian feature jitter prevents memorization on small batch
            bx_noisy = bx + 0.02 * torch.randn_like(bx)
            optimizer.zero_grad()
            logits = classifier(bx_noisy)
            loss = criterion(logits, by)
            loss.backward()
            optimizer.step()
            total_loss += float(loss.item()) * len(bx)
        scheduler.step()

        classifier.eval()
        with torch.inference_mode():
            dv_probs = torch.softmax(classifier(torch.from_numpy(X_dv)), dim=1)[:, 1].numpy()
            dv_auc = float(roc_auc_score(y_dv, dv_probs))

        if dv_auc > best_dev_auc:
            best_dev_auc = dv_auc
            best_epoch = epoch
            best_state = {k: v.cpu().clone() for k, v in classifier.state_dict().items()}

        if epoch % 10 == 0 or epoch == 1 or epoch == args.epochs:
            print(f"Epoch {epoch:02d}/{args.epochs} | loss={total_loss/len(X_tr):.4f} | dev_auc={dv_auc:.4f}", flush=True)

    assert best_state is not None
    classifier.load_state_dict(best_state)
    classifier.eval()

    with torch.inference_mode():
        dv_probs = torch.softmax(classifier(torch.from_numpy(X_dv)), dim=1)[:, 1].numpy()
        ev_probs = torch.softmax(classifier(torch.from_numpy(X_ev)), dim=1)[:, 1].numpy()

    dev_metrics = compute_metrics(y_dv, dv_probs)
    eval_metrics = compute_metrics(y_ev, ev_probs, threshold=0.50)
    eval_cal_metrics = compute_metrics(y_ev, ev_probs, threshold=dev_metrics["threshold"])

    # Per-unseen-attack recall in eval
    per_attack = {}
    for atk in sorted(set(atk_ev)):
        if atk == "-":
            continue
        mask = atk_ev == atk
        if mask.sum() > 0:
            per_attack[str(atk)] = {
                "count": int(mask.sum()),
                "mean_spoof_prob": round(float(ev_probs[mask].mean()), 4),
                "recall_at_0.5": round(float((ev_probs[mask] >= 0.50).mean()), 4),
            }

    torch.save(
        {
            "state_dict": best_state,
            "best_epoch": best_epoch,
            "dev_threshold": dev_metrics["threshold"],
            "n_train": int(len(X_tr)),
            "n_dev": int(len(X_dv)),
            "n_eval": int(len(X_ev)),
        },
        OUT_WEIGHTS,
    )

    report = {
        "model": "Wav2Vec 2.0 Base (Frozen 94.3M) + Trained Linear/MLP Classification Head",
        "dataset": "ASVspoof 2019 Logical Access (Speaker & Unseen-Attack Split)",
        "best_epoch": best_epoch,
        "train_samples": int(len(X_tr)),
        "dev_samples": int(len(X_dv)),
        "eval_unseen_samples": int(len(X_ev)),
        "dev_metrics": dev_metrics,
        "eval_unseen_at_0.50": eval_metrics,
        "eval_unseen_at_dev_threshold": eval_cal_metrics,
        "eval_per_unseen_attack": per_attack,
    }
    OUT_METRICS.write_text(json.dumps(report, indent=2), encoding="utf-8")

    print("\n=== Wav2Vec 2.0 Head Training Complete ===", flush=True)
    print(f"Saved weights -> {OUT_WEIGHTS}", flush=True)
    print("DEV Metrics (seen attacks A01-A06, unseen speakers):", dev_metrics, flush=True)
    print("EVAL Metrics (UNSEEN attacks A07-A19 @ th=0.50):", eval_metrics, flush=True)
    print("EVAL Metrics (UNSEEN attacks A07-A19 @ dev_th):", eval_cal_metrics, flush=True)
    print("Per-Attack Eval Breakdown:", json.dumps(per_attack, indent=2), flush=True)


if __name__ == "__main__":
    main()
