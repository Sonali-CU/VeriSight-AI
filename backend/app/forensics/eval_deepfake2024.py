"""
Evaluation-Only Runner for Gated `nuriachandra/Deepfake-Eval-2024` Benchmark
===========================================================================
Honors the official Deepfake-Eval-2024 CC-BY-SA-4.0 Terms of Use:
  - Strictly EVALUATION-ONLY (zero training, fine-tuning, or threshold fitting).
  - Never stores credentials on disk; reads optional HF_TOKEN from environment.
  - Reports clear HTTP 403 gating status if repo author approval is still pending.
"""

from __future__ import annotations

import csv
import io
import json
import os
from pathlib import Path

import requests
from PIL import Image

from backend.app.inference.audio_detector import predict_audio
from backend.app.inference.image_detector import predict_image
from backend.app.inference.temporal_video_detector import predict_temporal_video

PROJECT_ROOT = Path(__file__).resolve().parents[3]
REPO_ID = "nuriachandra/Deepfake-Eval-2024"
OUT_JSON = PROJECT_ROOT / "models" / "deepfake2024_eval_metrics.json"


def check_deepfake2024_access(hf_token: str | None = None) -> tuple[bool, int, str]:
    """Verifies whether the provided Hugging Face token has author-approved file access."""
    token = (hf_token or os.environ.get("HF_TOKEN") or "").strip()
    if not token:
        return False, 401, "HF_TOKEN environment variable not set."

    headers = {"Authorization": f"Bearer {token}"}
    probe_url = f"https://huggingface.co/datasets/{REPO_ID}/resolve/main/image-metadata-publish.csv"
    resp = requests.get(probe_url, headers=headers, timeout=20)
    if resp.status_code == 200:
        return True, 200, "Authorized access granted to Deepfake-Eval-2024 files."
    return False, resp.status_code, resp.text.strip()[:240]


def run_evaluation(max_per_modality: int = 10) -> dict:
    token = os.environ.get("HF_TOKEN", "").strip()
    ok, status_code, detail = check_deepfake2024_access(token)
    if not ok:
        payload = {
            "dataset": REPO_ID,
            "status": "blocked_awaiting_approval" if status_code == 403 else "unauthorized",
            "http_status": status_code,
            "detail": detail,
            "terms": "Evaluation-only (CC-BY-SA-4.0); awaiting repo author approval on Hugging Face.",
        }
        OUT_JSON.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        return payload

    headers = {"Authorization": f"Bearer {token}"}
    cache_dir = PROJECT_ROOT / "data" / "deepfake_eval_2024"
    cache_dir.mkdir(parents=True, exist_ok=True)
    results = {"dataset": REPO_ID, "status": "evaluated", "evaluation_only": True, "modalities": {}}

    # Stream small balanced image evaluation sample once approved
    img_csv = requests.get(
        f"https://huggingface.co/datasets/{REPO_ID}/resolve/main/image-metadata-publish.csv",
        headers=headers,
        timeout=30,
    ).text
    rows = list(csv.DictReader(io.StringIO(img_csv)))
    real_rows = [r for r in rows if "real" in str(r).lower()][:max_per_modality]
    fake_rows = [r for r in rows if "fake" in str(r).lower()][:max_per_modality]

    correct = 0
    total = 0
    for row in real_rows + fake_rows:
        fname = row.get("filename") or row.get("image_path") or row.get("file") or ""
        if not fname:
            continue
        rel = fname if "/" in fname else f"image-data/{fname}"
        dest = cache_dir / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        if not dest.exists():
            r_file = requests.get(f"https://huggingface.co/datasets/{REPO_ID}/resolve/main/{rel}", headers=headers, timeout=30)
            if not r_file.ok:
                continue
            dest.write_bytes(r_file.content)
        expected_fake = "fake" in str(row.get("label") or row.get("ground_truth") or "").lower()
        pred = predict_image(Image.open(dest), include_gradcam=False)
        pred_fake = pred.get("prediction", "").lower() == "fake"
        correct += int(pred_fake == expected_fake)
        total += 1

    results["modalities"]["image"] = {
        "evaluated": total,
        "accuracy": round(correct / max(1, total), 4),
    }
    OUT_JSON.write_text(json.dumps(results, indent=2), encoding="utf-8")
    return results


if __name__ == "__main__":
    out = run_evaluation()
    print(json.dumps(out, indent=2), flush=True)
