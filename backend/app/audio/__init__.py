"""Audio deepfake forensics and detection package."""

from .model import AudioSpoofCNN
from .wav2vec2_model import Wav2Vec2AudioDetector

__all__ = ["AudioSpoofCNN", "Wav2Vec2AudioDetector"]
