"""
VeriSight AI Data Preprocessing Pipeline Package.
Extracts aligned 224x224 face crops from videos and 64-band Log-Mel spectrogram tensors from audio.
"""

from .face_cropper import FaceCropper, crop_face_from_frame, crop_video_faces
from .audio_preprocessor import AudioMelPreprocessor, extract_logmel_tensor
from .batch_pipeline import process_video_dataset, process_audio_dataset

__all__ = [
    "FaceCropper",
    "crop_face_from_frame",
    "crop_video_faces",
    "AudioMelPreprocessor",
    "extract_logmel_tensor",
    "process_video_dataset",
    "process_audio_dataset"
]
