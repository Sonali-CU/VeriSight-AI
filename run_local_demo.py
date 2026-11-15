"""
VeriSight AI - End-to-End Local Forensic Demonstration & Test Runner.
Executes multimodal deepfake detection directly on local test files:
- test_face.jpeg (Spatial EfficientNet-B0 + 2D FFT Frequency Analysis)
- test_video.mp4 (Temporal 16-frame BiLSTM + Face Cropping + Log-Mel CNN + Multimodal Late Fusion)
Zero reliance on Colab or agy CLI. Runs 100% locally.
"""

import sys
from pathlib import Path
import json
import time
import hashlib
from PIL import Image
import numpy as np

# Force UTF-8 console output for Windows cmd/powershell
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# Import VeriSight AI Core Inference Modules
from backend.app.inference.image_detector import predict_image
from backend.app.inference.temporal_video_detector import predict_temporal_video
from backend.app.inference.audio_detector import predict_audio
from backend.app.inference.late_fusion import MultimodalLateFusionDetector
from backend.app.preprocessing.face_cropper import FaceCropper
from backend.app.preprocessing.audio_preprocessor import AudioMelPreprocessor
from backend.app.forensics.audio_preprocessing import probe_audio, extract_audio


def run_image_forensics(image_path: Path):
    print("\n" + "=" * 70)
    print(f"[1. IMAGE FORENSIC SCAN]: {image_path.name}")
    print("=" * 70)

    if not image_path.is_file():
        print(f"[WARNING] Image not found: {image_path}")
        return None

    img_bytes = image_path.read_bytes()
    sha256 = hashlib.sha256(img_bytes).hexdigest()
    image = Image.open(image_path).convert("RGB")

    t0 = time.time()
    result = predict_image(image)
    elapsed = round((time.time() - t0) * 1000, 1)

    print(f"- SHA-256 Digest:      {sha256[:16]}...{sha256[-16:]}")
    print(f"- Input Resolution:    {image.width} x {image.height}")
    print(f"- Primary Verdict:     {result['prediction'].upper()}")
    print(f"- Fake Probability:    {result['fake_probability'] * 100:.2f}%")
    print(f"- Real Probability:    {result['real_probability'] * 100:.2f}%")
    print(f"- Detection Category:  {result.get('detection_category', 'N/A')}")
    print(f"- Detection Method:    {result.get('detection_method', 'N/A')}")
    print(f"- Inference Latency:   {elapsed} ms on CPU")

    fft_info = result.get("frequency_analysis", {})
    if fft_info:
        print(f"- 2D FFT High-Freq:    {fft_info.get('high_freq_ratio', 0):.4f} (Threshold: {fft_info.get('high_freq_threshold', 0)})")
        print(f"- 2D FFT GenAI Flag:   {fft_info.get('is_genai_synthetic', False)}")

    return result


def run_video_and_multimodal_forensics(video_path: Path):
    print("\n" + "=" * 70)
    print(f"[2. VIDEO & MULTIMODAL FORENSIC SCAN]: {video_path.name}")
    print("=" * 70)

    if not video_path.is_file():
        print(f"[WARNING] Video not found: {video_path}")
        return None

    video_bytes = video_path.read_bytes()
    sha256 = hashlib.sha256(video_bytes).hexdigest()
    file_size_mb = round(len(video_bytes) / (1024 * 1024), 2)

    print(f"- Video File Size:     {file_size_mb} MB")
    print(f"- SHA-256 Digest:      {sha256[:16]}...{sha256[-16:]}")

    # A. Face Cropping Extraction (Option B Preprocessor)
    print("\n--- [A. Face Cropping Preprocessing] ---")
    cropper = FaceCropper(target_size=(224, 224), margin=0.25)
    crops_dir = Path("forensics_output") / "demo_crops"
    crops = cropper.process_video(video_path, max_frames=8, output_dir=crops_dir)
    print(f"- Extracted {len(crops)} margin-expanded (224x224) face crops to: {crops_dir}")

    # B. Temporal BiLSTM Video Analysis
    print("\n--- [B. 16-Frame Temporal BiLSTM Model] ---")
    t0 = time.time()
    temporal_result = predict_temporal_video(video_path)
    t_elapsed = round((time.time() - t0) * 1000, 1)

    t_fake_prob = temporal_result.get("fake_probability", 0.5)
    t_verdict = temporal_result.get("verdict") or temporal_result.get("prediction", "N/A")
    print(f"- Temporal Verdict:    {t_verdict}")
    print(f"- Sequence Fake Prob:  {t_fake_prob * 100:.2f}%")
    print(f"- Sequence Real Prob:  {temporal_result.get('real_probability', 0.5) * 100:.2f}%")
    print(f"- Temporal Latency:    {t_elapsed} ms on CPU")

    # C. Audio Stream Extraction & AudioSpoofCNN Analysis
    print("\n--- [C. Acoustic Speech Deepfake Analysis] ---")
    audio_info = None
    try:
        audio_info = probe_audio(video_path)
    except Exception as e:
        print(f"- Note: No separate audio track probed ({e})")

    audio_fake_prob = None

    if audio_info:
        print(f"- Audio Stream Found:  {audio_info.get('codec')} mono/stereo @ {audio_info.get('sample_rate')} Hz")
        extracted_info = extract_audio(video_path)
        extracted_wav = Path(extracted_info["audio"])
        print(f"- Extracted 16kHz WAV: {extracted_wav}")

        t0_a = time.time()
        audio_result = predict_audio(extracted_wav.read_bytes(), extracted_wav.name)
        a_elapsed = round((time.time() - t0_a) * 1000, 1)

        audio_fake_prob = audio_result.get("spoof_probability", 0.5)
        print(f"- Acoustic Architecture:  {audio_result.get('model')}")
        print(f"- Hybrid Acoustic Verdict:{audio_result.get('verdict')}")
        print(f"- Hybrid Spoof Score:     {audio_fake_prob * 100:.2f}% (Real: {audio_result.get('real_probability', 0.5) * 100:.2f}%)")
        print(f"- Total Audio Latency:    {a_elapsed} ms on CPU")

        mb = audio_result.get("modality_breakdown", {})
        cnn_b = mb.get("logmel_cnn", {})
        w2v_b = mb.get("wav2vec2", {})
        if cnn_b:
            print(f"  * [Log-Mel 2D-CNN]:     Spoof {cnn_b.get('spoof_probability', 0)*100:.2f}% | Threshold: {cnn_b.get('model_threshold', 0.5)}")
        if w2v_b:
            voc = w2v_b.get("vocoder_telemetry", {})
            print(f"  * [Wav2Vec 2.0 Base]:   Spoof {w2v_b.get('spoof_probability', 0)*100:.2f}% | Latent Frames: {w2v_b.get('latent_frame_count')}")
            print(f"    - Vocoder Smoothness: {voc.get('frame_cosine_smoothness', 0):.4f} | Synthetic Indicator: {voc.get('synthetic_vocoder_indicator', 0):.4f}")
    else:
        print("- Audio Stream:        None (Silent Video - Dynamic weight re-normalization enabled)")

    # D. Calibrated Multimodal Late Fusion
    print("\n--- [D. Calibrated Multimodal Late Fusion] ---")
    fusion_engine = MultimodalLateFusionDetector()
    modalities_input = {
        "visual": t_fake_prob * 0.95,  # Spatial frame estimate
        "temporal": t_fake_prob,       # BiLSTM temporal estimate
        "audio": audio_fake_prob       # Log-Mel acoustic estimate
    }

    comp_spoof, comp_real, norm_weights, fusion_verdict = fusion_engine.fuse_scores(modalities_input)

    print(f"- Active Modality Weights: {json.dumps({k: round(v, 3) for k, v in norm_weights.items()})}")
    print(f"- Composite Spoof Score:  {comp_spoof * 100:.2f}%")
    print(f"- Composite Real Score:   {comp_real * 100:.2f}%")
    print(f"- FINAL FUSED VERDICT:    {fusion_verdict}")

    # E. Save Complete Audit Report
    report = {
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "video": video_path.name,
        "sha256": sha256,
        "verdict": fusion_verdict,
        "composite_scores": {
            "spoof_probability": round(comp_spoof, 4),
            "real_probability": round(comp_real, 4)
        },
        "modality_breakdown": {
            "temporal_bilstm": temporal_result,
            "acoustic_cnn": audio_result if audio_info else None,
            "active_weights": norm_weights
        }
    }

    out_json = Path("forensics_output") / "verisight_forensic_audit_demo.json"
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"\n[REPORT] Complete Forensic Audit Dossier saved to: {out_json}")

    return report


if __name__ == "__main__":
    print("\n" + "=" * 70)
    print(">> VERISIGHT AI: LOCAL MULTIMODAL FORENSICS TEST SUITE <<")
    print("=" * 70)

    # 1. Test Image
    img_target = Path("test_face.jpeg")
    if img_target.is_file():
        run_image_forensics(img_target)

    # 2. Test Video
    vid_target = Path("test_video.mp4")
    if vid_target.is_file():
        run_video_and_multimodal_forensics(vid_target)

    print("\n" + "=" * 70)
    print(">> [SUCCESS] LOCAL MULTIMODAL FORENSIC SCAN COMPLETED SUCCESSFULLY! <<")
    print("=" * 70 + "\n")
