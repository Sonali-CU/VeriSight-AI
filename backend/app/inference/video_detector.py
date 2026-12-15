
import cv2
import numpy as np

from io import BytesIO
from pathlib import Path
from tempfile import NamedTemporaryFile

from PIL import Image

from .image_detector import predict_image
from ..forensics.explainability import build_video_dual_evidence


def predict_video(
    video_bytes: bytes,
    filename: str,
    max_frames: int = 8
):
    """
    Performs frame-based deepfake detection on a video.

    Samples up to max_frames evenly distributed frames,
    predicts each frame using EfficientNet-B0, and averages
    the real/fake probabilities.
    """

    if not video_bytes:
        raise ValueError("Uploaded video is empty.")

    suffix = Path(filename).suffix.lower()

    if suffix not in {".mp4", ".mov", ".avi"}:
        raise ValueError("Unsupported video format.")

    if max_frames < 1:
        raise ValueError("max_frames must be at least 1.")

    temp_path = None
    capture = None

    try:
        with NamedTemporaryFile(
            suffix=suffix,
            delete=False
        ) as temp_file:
            temp_file.write(video_bytes)
            temp_path = temp_file.name

        capture = cv2.VideoCapture(temp_path)

        if not capture.isOpened():
            raise ValueError("Unable to open the uploaded video.")

        total_frames = int(
            capture.get(cv2.CAP_PROP_FRAME_COUNT)
        )

        if total_frames <= 0:
            raise ValueError("Video contains no readable frames.")

        sample_count = min(max_frames, total_frames)

        frame_indices = np.linspace(
            0,
            total_frames - 1,
            num=sample_count,
            dtype=int
        )

        target_set = set(int(i) for i in frame_indices)
        max_target = max(target_set)
        sampled_bgr = []
        frame_pos = 0
        while frame_pos <= max_target:
            if frame_pos in target_set:
                ok, frame = capture.read()
                if ok:
                    sampled_bgr.append((frame_pos, frame))
            else:
                if not capture.grab():
                    break
            frame_pos += 1

        frame_results = []
        best_frame_data = None
        best_fake_score = -1.0

        for frame_index, frame in sampled_bgr:
            rgb_frame = cv2.cvtColor(
                frame,
                cv2.COLOR_BGR2RGB
            )

            image = Image.fromarray(rgb_frame)

            # Skip per-frame Grad-CAM for ~8x faster video analysis
            result = predict_image(image, include_gradcam=False)
            spec = result.get("specialist_scores", {}) or {}
            freq = result.get("frequency_telemetry", {}) or {}
            f_fake = float(result["fake_probability"])
            if f_fake > best_fake_score:
                best_fake_score = f_fake
                best_frame_data = (int(frame_index), result)

            frame_results.append({
                "frame_number": int(frame_index),
                "prediction": result["prediction"],
                "real_probability": float(result["real_probability"]),
                "fake_probability": f_fake,
                "ffpp_fake": float(spec.get("ffpp_facial_deepfake", f_fake)),
                "genai_prob": float(spec.get("genai_diffusion", 0.0)),
                "spectral_ratio": float(freq.get("spectral_ratio", 0.0)),
                "classification_category": result.get("classification_category", "INCONCLUSIVE"),
            })

        if not frame_results:
            raise ValueError("Could not extract any readable video frames.")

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

    finally:
        if capture is not None:
            capture.release()

        if temp_path is not None:
            Path(temp_path).unlink(missing_ok=True)
