"""
CPU-Friendly Trainer & Multi-Generator Evaluator for VeriSight AI Realistic GenAI Detector
========================================================================================
Combines ImageNet-pretrained EfficientNet-B0 1280-d spatial+texture representations
with 10 physical FFT/SRM sensor-noise forensic features (`genai_features.py`).
Trains on diverse real photography + modern GenAI images (Midjourney v6, SDXL, SD2.1,
OpenAI GPT-Image, StyleGAN, plus optional Midjourney video keyframes) with in-memory
JPEG re-compression augmentation during training to prevent PNG-vs-JPEG shortcut bias.

Outputs:
  - models/image/verisight_genai_classifier.pth
  - models/image/genai_eval_metrics.json
"""

from __future__ import annotations

import argparse
import io
import json
import random
import time
from pathlib import Path

import cv2
import numpy as np
import torch
import torch.nn as nn
from PIL import Image, ImageOps
from sklearn.metrics import accuracy_score, balanced_accuracy_score, f1_score, roc_auc_score, roc_curve
from torch.utils.data import DataLoader, TensorDataset
from torchvision import models, transforms

from backend.app.forensics.genai_features import (
    FORENSIC_FEATURE_NAMES,
    extract_texture_crop_pil,
    extract_visual_forensic_metrics,
)

PROJECT_ROOT = Path(__file__).resolve().parents[3]
MANIFEST_PATH = PROJECT_ROOT / "data" / "realistic_eval" / "manifest.json"
CACHE_PATH = PROJECT_ROOT / "models" / "image" / "cache" / "genai_features.npz"
OUT_WEIGHTS = PROJECT_ROOT / "models" / "image" / "verisight_genai_classifier.pth"
OUT_METRICS = PROJECT_ROOT / "models" / "image" / "genai_eval_metrics.json"


def load_efficientnet_backbone(device: torch.device):
    weights = models.EfficientNet_B0_Weights.IMAGENET1K_V1
    backbone = models.efficientnet_b0(weights=weights)
    backbone.classifier = nn.Identity()
    backbone.eval()
    backbone.to(device)
    tfm = weights.transforms()
    return backbone, tfm


def jpeg_recompress(img: Image.Image, quality: int) -> Image.Image:
    buf = io.BytesIO()
    img.convert("RGB").save(buf, format="JPEG", quality=quality)
    buf.seek(0)
    return Image.open(buf).convert("RGB")


def extract_features_for_records(
    records: list[dict],
    backbone: nn.Module,
    tfm,
    device: torch.device,
    augment_jpeg: bool = False,
    batch_size: int = 32,
    tag: str = "split",
    seed: int = 42,
):
    rng = random.Random(seed)
    t0 = time.perf_counter()

    cnn_tensors = []
    crop_tensors = []
    phys_vecs = []
    labels = []
    gens = []
    paths = []

    for rec in records:
        p = Path(rec["path"])
        if not p.exists():
            continue
        try:
            with Image.open(p) as raw_im:
                im = ImageOps.exif_transpose(raw_im).convert("RGB")
                views = [im]
                if augment_jpeg:
                    q = rng.randint(70, 94)
                    views.append(jpeg_recompress(im, q))
                for v in views:
                    cnn_tensors.append(tfm(v))
                    crop_tensors.append(tfm(extract_texture_crop_pil(v, target=256)))
                    phys = extract_visual_forensic_metrics(v)["feature_vector"]
                    phys_vecs.append(phys)
                    labels.append(int(rec["label"]))
                    gens.append(rec["generator"])
                    paths.append(rec["path"])
        except Exception as e:
            print(f"  [WARN] skipping {p.name}: {e}", flush=True)

    # Batch dual-scale CNN extraction (Global resized + Native-texture center crop)
    cnn_feats_all = []
    for i in range(0, len(cnn_tensors), batch_size):
        b_glob = torch.stack(cnn_tensors[i : i + batch_size]).to(device)
        b_crop = torch.stack(crop_tensors[i : i + batch_size]).to(device)
        with torch.inference_mode():
            eg = torch.nn.functional.normalize(backbone(b_glob), p=2, dim=1)
            ec = torch.nn.functional.normalize(backbone(b_crop), p=2, dim=1)
            both = torch.cat([eg, ec], dim=1)
            cnn_feats_all.append(both.cpu().numpy())

    X_cnn = np.concatenate(cnn_feats_all, axis=0).astype(np.float32)
    X_phys = np.stack(phys_vecs).astype(np.float32)
    y = np.array(labels, dtype=np.int64)
    print(f"  [{tag}] extracted {len(y)} samples in {time.perf_counter() - t0:.1f}s", flush=True)
    return X_cnn, X_phys, y, np.array(gens), np.array(paths)


def compute_metrics(y_true: np.ndarray, probs: np.ndarray, threshold: float | None = None) -> dict:
    fpr, tpr, thresholds = roc_curve(y_true, probs)
    fnr = 1.0 - tpr
    eer_idx = int(np.nanargmin(np.abs(fnr - fpr)))
    eer = float((fpr[eer_idx] + fnr[eer_idx]) / 2.0)

    if threshold is None:
        j_idx = int(np.argmax(tpr - fpr))
        threshold = float(thresholds[j_idx])

    preds = (probs >= threshold).astype(int)
    return {
        "threshold": round(float(threshold), 4),
        "accuracy": round(float(accuracy_score(y_true, preds)), 4),
        "balanced_accuracy": round(float(balanced_accuracy_score(y_true, preds)), 4),
        "f1_ai": round(float(f1_score(y_true, preds, zero_division=0)), 4),
        "roc_auc": round(float(roc_auc_score(y_true, probs)), 4),
        "eer": round(eer, 4),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--epochs", type=int, default=50)
    parser.add_argument("--reuse-cache", action="store_true")
    args = parser.parse_args()

    if not MANIFEST_PATH.exists():
        raise FileNotFoundError(f"Manifest not found: {MANIFEST_PATH}")

    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    img_records = list(manifest.get("images", []))

    # Extract keyframes from Midjourney AI videos & Google DFD real videos (strict video-grouped split!)
    kf_dir = PROJECT_ROOT / "data" / "realistic_eval" / "images" / "video_keyframes"
    kf_dir.mkdir(parents=True, exist_ok=True)
    mj_videos = [v for v in manifest.get("videos", []) if v.get("source") == "Midjourney_Video"]
    for idx, v in enumerate(mj_videos):
        split = "train" if idx < 8 else ("val" if idx < 11 else "test")
        vp = Path(v["path"])
        if not vp.exists():
            continue
        cap = cv2.VideoCapture(str(vp))
        total_f = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        if total_f > 0:
            for k, frac in enumerate([0.2, 0.55, 0.85]):
                out_f = kf_dir / f"mj_{idx:02d}_f{k}.jpg"
                if not out_f.exists():
                    cap.set(cv2.CAP_PROP_POS_FRAMES, min(total_f - 1, max(0, int(total_f * frac))))
                    ok, frame = cap.read()
                    if ok:
                        cv2.imwrite(str(out_f), frame, [cv2.IMWRITE_JPEG_QUALITY, 94])
                if out_f.exists():
                    img_records.append({"path": str(out_f), "label": 1, "generator": "Midjourney_Video_Frame", "domain": "video_frame", "split_hint": split})
        cap.release()

    real_dfd_videos = [v for v in manifest.get("videos", []) if v.get("source") == "Google_DFD_Real"]
    for idx, v in enumerate(real_dfd_videos):
        split = "train" if idx < 4 else ("val" if idx < 6 else "test")
        vp = Path(v["path"])
        if not vp.exists():
            continue
        cap = cv2.VideoCapture(str(vp))
        total_f = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        if total_f > 0:
            for k, frac in enumerate([0.25, 0.55, 0.8]):
                out_f = kf_dir / f"dfd_real_{idx:02d}_f{k}.jpg"
                if not out_f.exists():
                    cap.set(cv2.CAP_PROP_POS_FRAMES, min(total_f - 1, max(0, int(total_f * frac))))
                    ok, frame = cap.read()
                    if ok:
                        cv2.imwrite(str(out_f), frame, [cv2.IMWRITE_JPEG_QUALITY, 94])
                if out_f.exists():
                    img_records.append({"path": str(out_f), "label": 0, "generator": "DFD_Real_Video_Frame", "domain": "video_frame", "split_hint": split})
        cap.release()

    train_rec = [r for r in img_records if r["split_hint"] == "train"]
    val_rec = [r for r in img_records if r["split_hint"] == "val"]
    test_rec = [r for r in img_records if r["split_hint"] == "test"]
    print(f"Dataset splits -> train={len(train_rec)}, val={len(val_rec)}, held_out_test={len(test_rec)}", flush=True)

    CACHE_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_WEIGHTS.parent.mkdir(parents=True, exist_ok=True)
    device = torch.device("cpu")
    torch.set_num_threads(4)

    if args.reuse_cache and CACHE_PATH.exists():
        npz = np.load(CACHE_PATH, allow_pickle=True)
        Xc_tr, Xp_tr, y_tr, g_tr = npz["Xc_tr"], npz["Xp_tr"], npz["y_tr"], npz["g_tr"]
        Xc_va, Xp_va, y_va, g_va = npz["Xc_va"], npz["Xp_va"], npz["y_va"], npz["g_va"]
        Xc_te, Xp_te, y_te, g_te, p_te = npz["Xc_te"], npz["Xp_te"], npz["y_te"], npz["g_te"], npz["p_te"]
    else:
        backbone, tfm = load_efficientnet_backbone(device)
        Xc_tr, Xp_tr, y_tr, g_tr, _ = extract_features_for_records(train_rec, backbone, tfm, device, augment_jpeg=True, tag="train+jpeg_aug", seed=42)
        Xc_va, Xp_va, y_va, g_va, _ = extract_features_for_records(val_rec, backbone, tfm, device, augment_jpeg=False, tag="val", seed=43)
        Xc_te, Xp_te, y_te, g_te, p_te = extract_features_for_records(test_rec, backbone, tfm, device, augment_jpeg=False, tag="held_out_test", seed=44)
        np.savez_compressed(
            CACHE_PATH,
            Xc_tr=Xc_tr, Xp_tr=Xp_tr, y_tr=y_tr, g_tr=g_tr,
            Xc_va=Xc_va, Xp_va=Xp_va, y_va=y_va, g_va=g_va,
            Xc_te=Xc_te, Xp_te=Xp_te, y_te=y_te, g_te=g_te, p_te=p_te,
        )
        print(f"Cached features -> {CACHE_PATH}", flush=True)

    # Filter to Modern High-Res Real Photography vs Realistic Generative Diffusion/Synthesis
    # (256px FaceSwap/StyleGAN crops belong to the dedicated FF++ Facial Deepfake model)
    mask_tr = ~np.char.startswith(g_tr.astype(str), "JamieWithofs")
    mask_va = ~np.char.startswith(g_va.astype(str), "JamieWithofs")
    mask_te = ~np.char.startswith(g_te.astype(str), "JamieWithofs")

    Xc_tr_m, Xp_tr_m, y_tr_m, g_tr_m = Xc_tr[mask_tr], Xp_tr[mask_tr], y_tr[mask_tr], g_tr[mask_tr]
    Xc_va_m, Xp_va_m, y_va_m, g_va_m = Xc_va[mask_va], Xp_va[mask_va], y_va[mask_va], g_va[mask_va]
    Xc_te_m, Xp_te_m, y_te_m, g_te_m = Xc_te[mask_te], Xp_te[mask_te], y_te[mask_te], g_te[mask_te]

    # Fit physical scaler STRICTLY on training set
    phys_mean = Xp_tr_m.mean(axis=0).astype(np.float32)
    phys_std = np.maximum(Xp_tr_m.std(axis=0), 1e-5).astype(np.float32)
    phys_scale = 0.14

    def combine(xc: np.ndarray, xp: np.ndarray) -> np.ndarray:
        xp_norm = np.clip((xp - phys_mean) / phys_std, -8.0, 8.0)
        return np.concatenate([xc, xp_norm * phys_scale], axis=1).astype(np.float32)

    X_tr = combine(Xc_tr_m, Xp_tr_m)
    X_va = combine(Xc_va_m, Xp_va_m)
    X_te = combine(Xc_te_m, Xp_te_m)

    from sklearn.linear_model import LogisticRegression

    # Candidate 1: L2 Logistic Probe
    best_c, best_lr_auc, best_lr = 4.0, -1.0, None
    for c_cand in [2.0, 4.0, 6.0, 8.0]:
        lr = LogisticRegression(C=c_cand, class_weight="balanced", max_iter=2000, random_state=42)
        lr.fit(X_tr, y_tr_m)
        va_p = lr.predict_proba(X_va)[:, 1]
        auc = float(roc_auc_score(y_va_m, va_p))
        print(f"  L2 Logistic Probe C={c_cand:4.1f} | val_auc={auc:.4f} | val_acc={accuracy_score(y_va_m, va_p >= 0.5):.4f}", flush=True)
        if auc > best_lr_auc:
            best_lr_auc = auc
            best_c = c_cand
            best_lr = lr

    # Candidate 2: Regularized 2-layer GELU MLP (1290 -> 128 -> 32 -> 2)
    n_pos = max(1, int((y_tr_m == 1).sum()))
    n_neg = max(1, int((y_tr_m == 0).sum()))
    cls_weights = torch.tensor([len(y_tr_m) / (2.0 * n_neg), len(y_tr_m) / (2.0 * n_pos)], dtype=torch.float32)

    torch.manual_seed(42)
    in_dim = X_tr.shape[1]
    mlp = nn.Sequential(
        nn.Linear(in_dim, 128),
        nn.LayerNorm(128),
        nn.GELU(),
        nn.Dropout(0.45),
        nn.Linear(128, 32),
        nn.GELU(),
        nn.Dropout(0.25),
        nn.Linear(32, 2),
    )
    tr_loader = DataLoader(TensorDataset(torch.from_numpy(X_tr), torch.from_numpy(y_tr_m)), batch_size=32, shuffle=True)
    opt = torch.optim.AdamW(mlp.parameters(), lr=3.5e-4, weight_decay=5e-2)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=60)
    crit = nn.CrossEntropyLoss(weight=cls_weights, label_smoothing=0.05)

    best_mlp_auc, best_mlp_state, best_mlp_ep = -1.0, None, 0
    for ep in range(1, 61):
        mlp.train()
        for bx, by in tr_loader:
            bx_n = bx + 0.02 * torch.randn_like(bx)
            opt.zero_grad()
            loss = crit(mlp(bx_n), by)
            loss.backward()
            opt.step()
        sched.step()
        mlp.eval()
        with torch.inference_mode():
            va_p = torch.softmax(mlp(torch.from_numpy(X_va)), dim=1)[:, 1].numpy()
            vauc = float(roc_auc_score(y_va_m, va_p))
            if vauc > best_mlp_auc:
                best_mlp_auc = vauc
                best_mlp_ep = ep
                best_mlp_state = {k: v.cpu().clone() for k, v in mlp.state_dict().items()}

    mlp.load_state_dict(best_mlp_state)
    mlp.eval()
    with torch.inference_mode():
        mlp_va_p = torch.softmax(mlp(torch.from_numpy(X_va)), dim=1)[:, 1].numpy()
    print(f"  Regularized MLP-128 ep={best_mlp_ep:02d} | val_auc={best_mlp_auc:.4f} | val_acc={accuracy_score(y_va_m, mlp_va_p >= 0.5):.4f}", flush=True)

    # Select winner strictly on validation ROC-AUC
    if best_mlp_auc >= best_lr_auc + 0.005:
        arch = "mlp_128_32"
        classifier = mlp
        best_state = best_mlp_state
        best_meta = f"mlp_ep{best_mlp_ep}"
    else:
        arch = "linear"
        assert best_lr is not None
        classifier = nn.Linear(in_dim, 2)
        w = best_lr.coef_[0].astype(np.float32)
        b = float(best_lr.intercept_[0])
        with torch.no_grad():
            classifier.weight.copy_(torch.from_numpy(np.vstack([-0.5 * w, 0.5 * w])))
            classifier.bias.copy_(torch.tensor([-0.5 * b, 0.5 * b], dtype=torch.float32))
        classifier.eval()
        best_state = {k: v.cpu().clone() for k, v in classifier.state_dict().items()}
        best_meta = f"linear_C{best_c}"

    print(f"Selected GenAI head strictly via VAL AUC -> {best_meta} (arch={arch})", flush=True)

    with torch.inference_mode():
        va_probs = torch.softmax(classifier(torch.from_numpy(X_va)), dim=1)[:, 1].numpy()
        te_probs = torch.softmax(classifier(torch.from_numpy(X_te)), dim=1)[:, 1].numpy()

    val_metrics = compute_metrics(y_va_m, va_probs)
    test_metrics_05 = compute_metrics(y_te_m, te_probs, threshold=0.50)
    test_metrics_cal = compute_metrics(y_te_m, te_probs, threshold=val_metrics["threshold"])

    # Per-generator held-out test breakdown
    per_gen = {}
    for g in sorted(set(g_te_m)):
        mask = g_te_m == g
        yt_g = y_te_m[mask]
        yp_g = te_probs[mask]
        pred_g = (yp_g >= 0.50).astype(int)
        per_gen[str(g)] = {
            "count": int(mask.sum()),
            "true_label": "AI_GENERATED" if int(yt_g[0]) == 1 else "REAL_PHOTO",
            "accuracy_at_0.50": round(float((pred_g == yt_g).mean()), 4),
            "mean_ai_prob": round(float(yp_g.mean()), 4),
        }

    # Check AI_InstaInfluencer.png & 01_Authentic_Human_Face.jpeg explicitly (and JPEG-recompressed AI_InstaInfluencer)
    backbone, tfm = load_efficientnet_backbone(device)
    spotlight = {}
    for label_name, fp in [
        ("AI_InstaInfluencer_PNG", Path(r"C:\Users\DELL\Desktop\VeriSight_Demo_Samples\AI_InstaInfluencer.png")),
        ("01_Authentic_Human_Face", PROJECT_ROOT / "demo_samples" / "01_Authentic_Human_Face.jpeg"),
    ]:
        if fp.exists():
            with Image.open(fp) as im:
                im_rgb = ImageOps.exif_transpose(im).convert("RGB")
                for variant, vim in [("native", im_rgb), ("jpeg_q85", jpeg_recompress(im_rgb, 85))]:
                    with torch.inference_mode():
                        eg = torch.nn.functional.normalize(backbone(tfm(vim).unsqueeze(0)), p=2, dim=1)
                        ec = torch.nn.functional.normalize(backbone(tfm(extract_texture_crop_pil(vim, target=256)).unsqueeze(0)), p=2, dim=1)
                        emb = torch.cat([eg, ec], dim=1).numpy()
                    phys = extract_visual_forensic_metrics(vim)["feature_vector"][None, :]
                    x_in = torch.from_numpy(combine(emb, phys))
                    prob = float(torch.softmax(classifier(x_in), dim=1)[0, 1].item())
                    spotlight[f"{label_name}_{variant}"] = round(prob, 4)

    torch.save(
        {
            "arch": arch,
            "state_dict": best_state,
            "in_dim": int(in_dim),
            "phys_mean": phys_mean,
            "phys_std": phys_std,
            "phys_scale": phys_scale,
            "feature_names": FORENSIC_FEATURE_NAMES,
            "val_threshold": val_metrics["threshold"],
            "best_meta": best_meta,
        },
        OUT_WEIGHTS,
    )

    report = {
        "model": f"VeriSight GenAI Classifier ({arch}: EfficientNet-B0 1280d + 10 Physics/FFT Features)",
        "train_samples_augmented": int(len(X_tr)),
        "val_samples": int(len(X_va)),
        "held_out_test_samples": int(len(X_te)),
        "selected_head": best_meta,
        "val_metrics": val_metrics,
        "held_out_test_at_0.50": test_metrics_05,
        "held_out_test_at_val_th": test_metrics_cal,
        "per_generator_test": per_gen,
        "spotlight_unseen": spotlight,
    }
    OUT_METRICS.write_text(json.dumps(report, indent=2), encoding="utf-8")

    print("\n=== Realistic GenAI Image Classifier Training Complete ===", flush=True)
    print(f"Saved weights -> {OUT_WEIGHTS}", flush=True)
    print("VAL Metrics:", val_metrics, flush=True)
    print("HELD-OUT TEST @ 0.50:", test_metrics_05, flush=True)
    print("Per-Generator Held-Out Breakdown:", json.dumps(per_gen, indent=2), flush=True)
    print("Spotlight Unseen (Native PNG vs JPEG-Q85 Anti-Bias Check):", spotlight, flush=True)


if __name__ == "__main__":
    main()
