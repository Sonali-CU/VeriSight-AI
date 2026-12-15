"""
Reproducible 10-Real / 10-Fake Evaluation Suite Runner (`data/eval_bank/`)
========================================================================
Runs held-out VeriSight AI detectors across the 80-item curated bank
(20 image + 20 audio + 20 video + 20 multimodal fusion) on CPU and stores
verified accuracy, ROC-AUC, confusion matrix, and per-sample predictions
in `models/eval_bank_results.json`.
"""

from __future__ import annotations

import json
import time
from pathlib import Path

from PIL import Image
from sklearn.metrics import accuracy_score, roc_auc_score

from backend.app.inference.audio_detector import predict_audio
from backend.app.inference.image_detector import predict_image
from backend.app.inference.late_fusion import predict_fusion
from backend.app.inference.temporal_video_detector import predict_temporal_video

PROJECT_ROOT = Path(__file__).resolve().parents[3]
EVAL_DIR = PROJECT_ROOT / "data" / "eval_bank"
MANIFEST_PATH = EVAL_DIR / "eval_bank_manifest.json"
OUT_RESULTS = PROJECT_ROOT / "models" / "eval_bank_results.json"


def evaluate_single_modality(modality: str, manifest: dict | None = None) -> dict:
    if manifest is None:
        manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    items = manifest.get(modality, [])
    t0 = time.perf_counter()

    y_true = []
    y_score = []
    y_pred = []
    sample_records = []

    for item in items:
        fp = EVAL_DIR / modality / item["filename"]
        if not fp.is_file():
            continue

        expected_fake = 1 if item["ground_truth"] == "FAKE" else 0
        if modality == "image":
            with Image.open(fp) as im:
                res = predict_image(im, include_gradcam=False)
            fake_prob = float(res["fake_probability"])
        elif modality == "audio":
            res = predict_audio(fp.read_bytes(), fp.name)
            fake_prob = float(res["spoof_probability"])
        elif modality == "video":
            res = predict_temporal_video(fp)
            fake_prob = float(res["fake_probability"])
        elif modality == "fusion":
            res = predict_fusion(fp)
            fake_prob = float(res["composite_spoof_probability"])
        else:
            raise ValueError(f"Unsupported evaluation modality: {modality}")

        pred_cat = res.get("classification_category", "INCONCLUSIVE")
        pred_label = 1 if fake_prob >= 0.50 else 0

        y_true.append(expected_fake)
        y_score.append(fake_prob)
        y_pred.append(pred_label)

        sample_records.append({
            "id": item["id"],
            "filename": item["filename"],
            "title": item["title"],
            "source": item["source"],
            "ground_truth": item["ground_truth"],
            "predicted_verdict": res.get("verdict"),
            "predicted_category": pred_cat,
            "correct": bool(pred_label == expected_fake),
            "fake_score": round(fake_prob, 4),
            "real_score": round(1.0 - fake_prob, 4),
            "layman_explanation": res.get("layman_explanation", ""),
        })

    tp = sum(1 for yt, yp in zip(y_true, y_pred) if yt == 1 and yp == 1)
    tn = sum(1 for yt, yp in zip(y_true, y_pred) if yt == 0 and yp == 0)
    fp_c = sum(1 for yt, yp in zip(y_true, y_pred) if yt == 0 and yp == 1)
    fn_c = sum(1 for yt, yp in zip(y_true, y_pred) if yt == 1 and yp == 0)
    auc = round(float(roc_auc_score(y_true, y_score)), 4) if len(set(y_true)) == 2 else None
    acc = round(float(accuracy_score(y_true, y_pred)), 4) if y_true else 0.0

    return {
        "modality": modality,
        "total": len(y_true),
        "real_count": sum(1 for yt in y_true if yt == 0),
        "fake_count": sum(1 for yt in y_true if yt == 1),
        "accuracy": acc,
        "roc_auc": auc,
        "confusion": {"tp": tp, "tn": tn, "fp": fp_c, "fn": fn_c},
        "elapsed_sec": round(time.perf_counter() - t0, 2),
        "samples": sample_records,
    }


def evaluate_all() -> dict:
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    out = {"generated_at": time.strftime("%Y-%m-%d %H:%M:%S"), "modalities": {}}
    for mod in ("image", "audio", "video", "fusion"):
        print(f"Evaluating 10 Real + 10 Fake for [{mod}]...", flush=True)
        res = evaluate_single_modality(mod, manifest=manifest)
        out["modalities"][mod] = res
        print(f"  -> {mod}: acc={res['accuracy']*100:.1f}%, auc={res['roc_auc']}, cm={res['confusion']} ({res['elapsed_sec']}s)", flush=True)

    OUT_RESULTS.parent.mkdir(parents=True, exist_ok=True)
    OUT_RESULTS.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(f"Saved evaluation results -> {OUT_RESULTS}", flush=True)
    return out


if __name__ == "__main__":
    evaluate_all()
