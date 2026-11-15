from pathlib import Path
import numpy as np
import cv2
import soundfile as sf
from io import BytesIO

from backend.app.preprocessing.face_cropper import FaceCropper, crop_face_from_frame
from backend.app.preprocessing.audio_preprocessor import AudioMelPreprocessor, extract_logmel_tensor


def test_face_cropper_synthetic_frame():
    """Verify face cropper outputs 224x224 RGB image with metadata."""
    # Create a synthetic 480x640 frame with a simulated face rectangle
    frame = np.ones((480, 640, 3), dtype=np.uint8) * 128
    # Draw simulated face skin region
    cv2.circle(frame, (320, 240), 80, (180, 200, 230), -1)

    cropper = FaceCropper(target_size=(224, 224), margin=0.25)
    crop, meta = cropper.crop_face(frame, return_rgb=True)

    assert crop.shape == (224, 224, 3)
    assert crop.dtype == np.uint8
    assert "bbox" in meta
    assert meta["output_size"] == (224, 224)


def test_audio_mel_preprocessor_synthetic_audio(tmp_path):
    """Verify AudioMelPreprocessor outputs standardized (64, 201) Log-Mel tensor."""
    sr = 16000
    t = np.linspace(0, 2.0, sr * 2, endpoint=False, dtype=np.float32)
    tone = 0.4 * np.sin(2 * np.pi * 300 * t) + 0.2 * np.sin(2 * np.pi * 1200 * t)

    test_wav = tmp_path / "test_synth.wav"
    sf.write(str(test_wav), tone, sr, format="WAV", subtype="PCM_16")

    processor = AudioMelPreprocessor(sample_rate=16000, duration_seconds=2.0)
    npy_dir = tmp_path / "mels"
    png_dir = tmp_path / "plots"

    result = processor.process_file(test_wav, output_npy_dir=npy_dir, output_png_dir=png_dir)

    assert result["sample_rate"] == 16000
    assert result["samples"] == 32000
    assert result["logmel_shape"] == [64, 201]

    # Check that .npy file was saved and can be loaded
    npy_path = Path(result["npy_path"])
    assert npy_path.is_file()
    loaded_mel = np.load(str(npy_path))
    assert loaded_mel.shape == (64, 201)
    assert loaded_mel.dtype == np.float32

    # Check standardization properties
    assert abs(float(loaded_mel.mean())) < 0.1
    assert abs(float(loaded_mel.std()) - 1.0) < 0.1
