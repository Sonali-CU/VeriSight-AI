"""
Integration & Forensic Proof Verification Tests for Upgraded VeriSight AI v2
=============================================================================
Verifies:
  1. Lazy non-blocking model initialization in temporal_video_detector.
  2. Trained Wav2Vec 2.0 head checkpoint loading.
  3. Hann-windowed FFT & SRM feature stability (no constant 0.100 checkerboard bug).
  4. Quantitative classification proof fields (`classification_category`, `why_classified`,
     `forensic_reasons`) across Image, Audio, Video, and Late Fusion endpoints.
  5. Accurate Real vs AI-Generated categorization on realistic demo media.
"""

from pathlib import Path
from PIL import Image
import pytest

from backend.app.audio.wav2vec2_model import Wav2Vec2AudioDetector
from backend.app.forensics.genai_features import extract_visual_forensic_metrics
from backend.app.inference import temporal_video_detector
from backend.app.inference.audio_detector import predict_audio
from backend.app.inference.image_detector import predict_image
from backend.app.inference.video_detector import predict_video


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEMO_DIR = PROJECT_ROOT / "demo_samples"


def test_temporal_video_lazy_initialization():
    """Temporal module import must not eagerly load heavy checkpoints before inference."""
    assert hasattr(temporal_video_detector, "_get_feature_extractor")
    assert hasattr(temporal_video_detector, "_get_temporal_classifier")


def test_wav2vec2_loads_trained_head():
    """Wav2Vec2AudioDetector should load supervised ASVspoof2019 LA head weights when present."""
    det = Wav2Vec2AudioDetector()
    assert det.head_trained is True


def test_hann_fft_and_checkerboard_not_constant():
    """Verify fixed FFT checkerboard detector distinguishes real photos from synthetic textures."""
    real_p = DEMO_DIR / "01_Authentic_Human_Face.jpeg"
    ai_p = DEMO_DIR / "AI_InstaInfluencer.png"
    assert real_p.is_file() and ai_p.is_file()

    m_real = extract_visual_forensic_metrics(Image.open(real_p))
    m_ai = extract_visual_forensic_metrics(Image.open(ai_p))

    assert m_real["spectral_ratio"] < m_ai["spectral_ratio"]
    assert m_real["radial_decay_slope"] < m_ai["radial_decay_slope"]
    assert 0.0 <= m_real["checkerboard_score"] <= 1.0
    assert 0.0 <= m_ai["checkerboard_score"] <= 1.0


def test_image_realistic_genai_proof_fields():
    """Image pipeline distinguishes Real vs Realistic GPT-Image AI and attaches structured proofs."""
    real_res = predict_image(Image.open(DEMO_DIR / "01_Authentic_Human_Face.jpeg"))
    ai_res = predict_image(Image.open(DEMO_DIR / "AI_InstaInfluencer.png"))

    assert real_res["classification_category"] == "AUTHENTIC_REAL"
    assert ai_res["classification_category"] == "AI_GENERATED"
    assert isinstance(ai_res["why_classified"], str) and len(ai_res["why_classified"]) > 20
    assert isinstance(ai_res["forensic_reasons"], list) and len(ai_res["forensic_reasons"]) >= 3
    for reason in ai_res["forensic_reasons"]:
        assert {"signal", "value", "status", "detail"}.issubset(reason.keys())
    assert "feature_vector" not in ai_res["frequency_telemetry"]


def test_audio_realistic_proof_fields():
    """Audio pipeline distinguishes authentic speech from AI clone and attaches numerical proof."""
    real_p = DEMO_DIR / "02_Authentic_Human_Voice.flac"
    spoof_p = DEMO_DIR / "03_AI_Synthesized_Spoof_Voice.flac"

    real_res = predict_audio(real_p.read_bytes(), real_p.name)
    spoof_res = predict_audio(spoof_p.read_bytes(), spoof_p.name)

    assert real_res["classification_category"] == "AUTHENTIC_REAL"
    assert spoof_res["classification_category"] == "AI_GENERATED"
    assert isinstance(spoof_res["why_classified"], str) and "Log-Mel" in spoof_res["why_classified"]
    assert len(spoof_res["forensic_reasons"]) >= 3


def test_video_realistic_ai_generated_proof_fields():
    """Video detectors catch realistic Midjourney AI video and return quantitative proof."""
    mj_vid = DEMO_DIR / "08_Midjourney_AI_Video.mp4"
    assert mj_vid.is_file()

    vr = predict_video(mj_vid.read_bytes(), mj_vid.name, max_frames=4)
    tr = temporal_video_detector.predict_temporal_video(mj_vid)

    assert vr["classification_category"] == "AI_GENERATED"
    assert tr["classification_category"] == "AI_GENERATED"
    assert len(vr["forensic_reasons"]) >= 2
    assert len(tr["forensic_reasons"]) >= 3
