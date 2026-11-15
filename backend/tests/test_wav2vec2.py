"""
Unit tests for Wav2Vec 2.0 self-supervised speech deepfake detection and hybrid ensemble.
"""

from io import BytesIO
import numpy as np
import pytest
import soundfile as sf
import torch

from backend.app.audio.wav2vec2_model import Wav2Vec2AudioDetector
from backend.app.inference.audio_detector import predict_audio, get_audio_detector


def create_synthetic_wav_bytes(duration_sec: float = 1.0, sr: int = 16000, freq_hz: float = 440.0) -> bytes:
    """Creates a temporary in-memory WAV file with a pure sine wave."""
    t = np.linspace(0, duration_sec, int(sr * duration_sec), endpoint=False)
    waveform = (0.5 * np.sin(2 * np.pi * freq_hz * t)).astype(np.float32)

    buf = BytesIO()
    sf.write(buf, waveform, sr, format="WAV", subtype="PCM_16")
    buf.seek(0)
    return buf.read()


def test_wav2vec2_detector_shapes():
    """Verify Wav2Vec2AudioDetector latent extraction, pooling dimensions, and output formatting."""
    detector = Wav2Vec2AudioDetector(device=torch.device("cpu"), freeze_encoder=True)

    # 1.5 seconds of 16kHz audio
    dummy_wav = torch.randn(1, int(16000 * 1.5))
    frames = detector.extract_latent_frames(dummy_wav)

    # Check temporal frame dimension and 768-dim embedding
    assert frames.dim() == 3
    assert frames.size(0) == 1
    assert frames.size(2) == 768
    assert frames.size(1) > 10

    # Check statistical pooling
    pooled = detector.pool_features(frames)
    assert pooled.shape == (1, 1536)

    # Check forward pass
    logits, pooled_out = detector(dummy_wav)
    assert logits.shape == (1, 2)
    assert pooled_out.shape == (1, 1536)

    # Check predict_waveform dictionary
    result = detector.predict_waveform(dummy_wav)
    assert "spoof_probability" in result
    assert "real_probability" in result
    assert "verdict" in result
    assert result["verdict"] in ["SPOOF-LIKE", "REAL-LIKE"]
    assert "vocoder_telemetry" in result
    assert "frame_cosine_smoothness" in result["vocoder_telemetry"]
    assert "synthetic_vocoder_indicator" in result["vocoder_telemetry"]


def test_audio_detector_hybrid_ensemble():
    """Verify that predict_audio integrates both Log-Mel CNN and Wav2Vec2 into hybrid ensemble."""
    wav_bytes = create_synthetic_wav_bytes(duration_sec=1.5, sr=16000, freq_hz=300.0)

    result = predict_audio(wav_bytes, "synthetic_test.wav")

    assert "verdict" in result
    assert "spoof_probability" in result
    assert "real_probability" in result
    assert 0.0 <= result["spoof_probability"] <= 1.0
    assert 0.0 <= result["real_probability"] <= 1.0
    assert abs(result["spoof_probability"] + result["real_probability"] - 1.0) < 1e-4

    # Verify hybrid model name and metadata
    assert "Wav2Vec" in result["model"]
    assert "ensemble_weights" in result
    assert result["ensemble_weights"]["wav2vec2"] > 0

    # Verify dual modality breakdown
    assert "modality_breakdown" in result
    assert "logmel_cnn" in result["modality_breakdown"]
    assert "wav2vec2" in result["modality_breakdown"]
    assert result["modality_breakdown"]["wav2vec2"] is not None
    assert "vocoder_telemetry" in result["modality_breakdown"]["wav2vec2"]
