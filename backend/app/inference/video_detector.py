
import os
import gc
import cv2
import numpy as np

from pathlib import Path
from tempfile import NamedTemporaryFile

from PIL import Image

from .image_detector import (
    combine_image_specialist_scores,
    release_ffpp_model,
    release_genai_model,
    score_ffpp_image,
    score_genai_image,
)
from ..forensics.explainability import build_video_dual_evidence
from ..forensics.genai_features import extract_visual_forensic_metrics


def _analyze_video_file(video_path: Path | str, max_frames: int = 8) -> dict:
    """Two-stage memory-safe frame analysis over an on-disk video file."""
    if max_frames < 1:
        raise ValueError("max_frames must be at least 1.")

    low_mem = os.getenv("VERISIGHT_LOW_MEM", "0") == "1"
    capture = cv2.VideoCapture(str(video_path))
    try:
        if not capture.isOpened():
            raise ValueError("Unable to open the uploaded video.")

        total_frames = int(capture.get(cv2.CAP_PROP_FRAME_COUNT))
        if total_frames <= 0:
            raise ValueError("Video contains no readable frames.")

        sample_count = min(max_frames, total_frames)
        frame_indices = np.linspace(0, total_frames - 1, num=sample_count, dtype=int)
        target_set = set(int(i) for i in frame_indices)
        max_target = max(target_set)

        sampled_frames: list[tuple[int, Image.Image]] = []
        frame_pos = 0
        while frame_pos <= max_target:
            if frame_pos in target_set:
                ok, frame = capture.read()
                if ok:
                    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                    sampled_frames.append((int(frame_pos), Image.fromarray(rgb_frame)))
            else:
                if not capture.grab():
                    break
            frame_pos += 1
    finally:
        capture.release()

    if not sampled_frames:
        raise ValueError("Could not extract any readable video frames.")

    # Stage 1: FaceForensics++ CNN + 2D FFT/SRM telemetry across sampled frames
    stage1_items = []
    for frame_index, pil_img in sampled_frames:
        ffpp_fake, face_detected, _ = score_ffpp_image(pil_img, include_gradcam=False)
        full_metrics = extract_visual_forensic_metrics(pil_img)
        phys_vec = full_metrics.pop("feature_vector")
        stage1_items.append({
            "frame_index": frame_index,
            "pil_img": pil_img,
            "ffpp_fake": ffpp_fake,
            "face_detected": face_detected,
            "freq_data": full_metrics,
            "phys_vec": phys_vec,
        })

    if low_mem:
        release_ffpp_model()

    # Stage 2: Dual-Scale GenAI scoring (never overlaps with FF++ model when low_mem=1)
    frame_results = []
    best_frame_data = None
    best_fake_score = -1.0

    for item in stage1_items:
        genai_prob = score_genai_image(item["pil_img"], phys_vec=item["phys_vec"])
        combined = combine_image_specialist_scores(
            ffpp_fake=item["ffpp_fake"],
            genai_prob=genai_prob,
            freq_data=item["freq_data"],
            face_detected=item["face_detected"],
        )
        f_fake = float(combined["adjusted_fake_prob"])
        f_real = float(combined["adjusted_real_prob"])
        frame_entry = {
            "frame_number": item["frame_index"],
            "prediction": "fake" if f_fake >= 0.5 else "real",
            "real_probability": round(f_real, 4),
            "fake_probability": round(f_fake, 4),
            "ffpp_fake": round(float(item["ffpp_fake"]), 4),
            "genai_prob": round(float(combined["genai_effective"]), 4),
            "spectral_ratio": round(float(item["freq_data"].get("spectral_ratio", 0.0)), 4),
            "classification_category": combined["category"],
        }
        frame_results.append(frame_entry)
        if f_fake > best_fake_score:
            best_fake_score = f_fake
            best_frame_data = (item["frame_index"], frame_entry)

    del stage1_items, sampled_frames
    if low_mem:
        release_genai_model()
        gc.collect()

    average_real = float(np.mean([item["real_probability"] for item in frame_results]))
    average_fake = float(np.mean([item["fake_probability"] for item in frame_results]))
    avg_ffpp = float(np.mean([item["ffpp_fake"] for item in frame_results]))
    avg_genai = float(np.mean([item["genai_prob"] for item in frame_results]))
    avg_sr = float(np.mean([item["spectral_ratio"] for item in frame_results]))

    if average_fake >= 0.54:
        prediction = "fake"
        verdict = "SPOOF-LIKE"
        category = "AI_GENERATED" if avg_genai >= 0.55 and avg_genai >= avg_ffpp - 0.10 else "FACIAL_DEEPFAKE"
    elif average_fake <= 0.45:
        prediction = "real"
        verdict = "REAL-LIKE"
        category = "AUTHENTIC_REAL"
    else:
        prediction = "fake" if average_fake >= 0.5 else "real"
        verdict = "INCONCLUSIVE"
        category = "INCONCLUSIVE"

    peak_idx, peak_res = best_frame_data
    fake_frames_count = sum(1 for r in frame_results if r["fake_probability"] >= 0.5)

    reasons = [
        {
            "signal": "Sampled Frame Spatial & GenAI Ensemble",
            "value": f"{fake_frames_count}/{len(frame_results)} frames flagged",
            "status": "anomaly" if fake_frames_count > len(frame_results) // 2 else "normal",
            "detail": (
                f"Across {len(frame_results)} evenly sampled frames (of {total_frames}), peak anomaly occurred at Frame #{peak_idx} "
                f"({peak_res['fake_probability'] * 100:.1f}% risk)."
            ),
        },
        {
            "signal": "FaceForensics++ vs Diffusion Frame Breakdown",
            "value": f"FF++ {avg_ffpp * 100:.1f}% · GenAI {avg_genai * 100:.1f}%",
            "status": "anomaly" if max(avg_ffpp, avg_genai) >= 0.5 else "normal",
            "detail": (
                f"Mean FaceSwap score={avg_ffpp * 100:.1f}%, mean Dual-Scale GenAI diffusion score={avg_genai * 100:.1f}%, "
                f"mean 2D FFT spectral ratio={avg_sr:.3f}."
            ),
        },
    ]

    if category == "AI_GENERATED":
        why = (
            f"Classified as AI-Generated Video ({average_fake * 100:.1f}% confidence): "
            f"frames consistently triggered the GenAI diffusion detector ({avg_genai * 100:.1f}% mean across {len(frame_results)} frames)."
        )
    elif category == "FACIAL_DEEPFAKE":
        why = (
            f"Classified as Manipulated Deepfake Video ({average_fake * 100:.1f}% confidence): "
            f"FF++ facial CNN flagged {fake_frames_count}/{len(frame_results)} frames (peak Frame #{peak_idx}: {peak_res['fake_probability'] * 100:.1f}%)."
        )
    elif category == "AUTHENTIC_REAL":
        why = (
            f"Classified as Authentic Real Video ({average_real * 100:.1f}% confidence): "
            f"all specialists stayed below manipulation thresholds (FF++ {avg_ffpp * 100:.1f}%, GenAI {avg_genai * 100:.1f}%)."
        )
    else:
        why = "Frame-averaged manipulation score falls inside the borderline forensic uncertainty range."

    dual = build_video_dual_evidence(
        category=category,
        real_prob=average_real,
        fake_prob=average_fake,
        temporal_df_prob=avg_ffpp,
        genai_prob=avg_genai,
        coherence=None,
        fft_ratio=avg_sr,
        face_detected=any(r.get("ffpp_fake", 0) != r.get("genai_prob", 0) for r in frame_results),
        frames_count=len(frame_results),
        flagged_frames=fake_frames_count,
        peak_frame=peak_idx,
        peak_prob=float(peak_res["fake_probability"]),
    )

    return {
        "prediction": prediction,
        "verdict": verdict,
        "classification_category": category,
        "real_probability": round(average_real, 4),
        "fake_probability": round(average_fake, 4),
        "confidence": round(max(average_real, average_fake), 4),
        "ffpp_fake_probability": round(avg_ffpp, 4),
        "genai_probability": round(avg_genai, 4),
        "why_classified": why,
        "forensic_reasons": reasons,
        **dual,
        "model": "EfficientNet-B0 (FF++ + Dual-Scale GenAI)",
        "analysis_method": "Frame-based multi-specialist probability aggregation",
        "total_video_frames": total_frames,
        "sampled_frames": len(frame_results),
        "frame_results": frame_results
    }


def predict_video_file(video_path: Path | str, max_frames: int = 8) -> dict:
    """Runs frame-based deepfake analysis directly from an on-disk video file path."""
    path = Path(video_path)
    if not path.is_file():
        raise ValueError(f"Video file not found: {path}")
    return _analyze_video_file(path, max_frames=max_frames)


def predict_video(
    video_bytes: bytes,
    filename: str,
    max_frames: int = 8
):
    """
    Performs frame-based deepfake detection on uploaded video bytes.
    """
    if not video_bytes:
        raise ValueError("Uploaded video is empty.")

    suffix = Path(filename).suffix.lower()
    if suffix not in {".mp4", ".mov", ".avi"}:
        raise ValueError("Unsupported video format.")

    if max_frames < 1:
        raise ValueError("max_frames must be at least 1.")

    temp_path = None
    try:
        with NamedTemporaryFile(suffix=suffix, delete=False) as temp_file:
            temp_file.write(video_bytes)
            temp_path = temp_file.name
        return _analyze_video_file(Path(temp_path), max_frames=max_frames)
    finally:
        if temp_path is not None:
            Path(temp_path).unlink(missing_ok=True)
