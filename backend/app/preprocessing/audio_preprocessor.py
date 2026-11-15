"""
Audio Mel Preprocessor for Acoustic Deepfake Forensics.
Standardizes speech audio to 16 kHz mono, windows to 2.0s (32,000 samples),
and computes normalized 64-band Log-Mel spectrogram arrays (64 x 201) and visual PNG artifacts.
"""

from pathlib import Path
from typing import Tuple, Optional, Dict, Any, Union
import numpy as np
import soundfile as sf
import torch
import torch.nn.functional as F
import torchaudio

try:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    HAS_MPL = True
except ImportError:
    HAS_MPL = False


class AudioMelPreprocessor:
    """
    Standardizes audio streams and extracts 64-band Log-Mel spectrograms.
    Compliant with the ASVspoof 2019 Logical Access (LA) evaluation protocol.
    """

    def __init__(
        self,
        sample_rate: int = 16000,
        duration_seconds: float = 2.0,
        n_fft: int = 512,
        hop_length: int = 160,
        n_mels: int = 64
    ):
        self.sample_rate = sample_rate
        self.duration_seconds = duration_seconds
        self.target_samples = int(sample_rate * duration_seconds)  # 32,000
        self.n_fft = n_fft
        self.hop_length = hop_length
        self.n_mels = n_mels

        # Singleton MelSpectrogram transform
        self.mel_transform = torchaudio.transforms.MelSpectrogram(
            sample_rate=self.sample_rate,
            n_fft=self.n_fft,
            hop_length=self.hop_length,
            n_mels=self.n_mels,
            power=2.0
        )

    def load_audio_waveform(self, audio_path: Union[str, Path]) -> Tuple[torch.Tensor, int]:
        """
        Loads an audio file (FLAC, WAV, MP3, OGG), downmixes to mono, and standardizes sample rate.
        """
        path = str(audio_path)
        audio, sr = sf.read(path, dtype="float32")

        if audio.ndim == 2:
            audio = audio.mean(axis=1)

        audio = np.nan_to_num(audio, copy=False)
        waveform = torch.from_numpy(np.asarray(audio, dtype=np.float32))

        if sr != self.sample_rate:
            waveform = torchaudio.functional.resample(waveform, orig_freq=sr, new_freq=self.sample_rate)

        # Enforce fixed target_samples (crop or right-pad)
        if waveform.numel() > self.target_samples:
            waveform = waveform[:self.target_samples]
        elif waveform.numel() < self.target_samples:
            waveform = F.pad(waveform, (0, self.target_samples - waveform.numel()))

        return waveform, self.sample_rate

    def compute_logmel(self, waveform: torch.Tensor) -> np.ndarray:
        """
        Computes standardized 64-band Log-Mel spectrogram.
        Returns:
            logmel_array: Shape (64, 201), dtype float32, zero-mean unit-variance normalized.
        """
        with torch.no_grad():
            if waveform.ndim == 1:
                waveform = waveform.unsqueeze(0)  # (1, T)

            mel = self.mel_transform(waveform)
            logmel = torch.log(mel + 1e-6)

            # Per-sample zero-mean unit-variance standardisation
            mean = logmel.mean()
            std = logmel.std() + 1e-6
            normalized = (logmel - mean) / std

            logmel_np = normalized.squeeze(0).cpu().numpy().astype(np.float32)

        return logmel_np

    def save_spectrogram_plot(
        self,
        logmel: np.ndarray,
        output_png_path: Union[str, Path],
        title: Optional[str] = None
    ) -> bool:
        """
        Renders a high-resolution forensic spectrogram PNG image for inspection.
        """
        if not HAS_MPL:
            return False

        out_path = Path(output_png_path)
        out_path.parent.mkdir(parents=True, exist_ok=True)

        fig, ax = plt.subplots(figsize=(6, 2.5), dpi=120)
        im = ax.imshow(logmel, origin="lower", aspect="auto", cmap="magma")
        ax.set_title(title or "64-Band Log-Mel Spectrogram", fontsize=9, color="#0F172A", fontweight="bold")
        ax.set_ylabel("Mel Frequency Bands", fontsize=8)
        ax.set_xlabel("Time Frames (Hop = 10 ms)", fontsize=8)
        ax.tick_params(labelsize=7)
        plt.colorbar(im, ax=ax, fraction=0.03, pad=0.04)
        plt.tight_layout()
        plt.savefig(str(out_path), bbox_inches="tight")
        plt.close(fig)
        return True

    def process_file(
        self,
        audio_path: Union[str, Path],
        output_npy_dir: Optional[Union[str, Path]] = None,
        output_png_dir: Optional[Union[str, Path]] = None
    ) -> Dict[str, Any]:
        """
        Processes a single audio file, computes Log-Mel, and saves .npy and .png caches if requested.
        """
        audio_path = Path(audio_path)
        if not audio_path.is_file():
            raise FileNotFoundError(f"Audio file not found: {audio_path}")

        stem = audio_path.stem
        waveform, sr = self.load_audio_waveform(audio_path)
        logmel = self.compute_logmel(waveform)

        npy_path = None
        if output_npy_dir:
            npy_dir = Path(output_npy_dir)
            npy_dir.mkdir(parents=True, exist_ok=True)
            npy_path = npy_dir / f"{stem}.npy"
            np.save(str(npy_path), logmel)

        png_path = None
        if output_png_dir:
            png_dir = Path(output_png_dir)
            png_dir.mkdir(parents=True, exist_ok=True)
            png_path = png_dir / f"{stem}.png"
            self.save_spectrogram_plot(logmel, png_path, title=f"Spectrogram: {stem}")

        return {
            "filename": audio_path.name,
            "stem": stem,
            "sample_rate": sr,
            "duration_seconds": self.duration_seconds,
            "samples": self.target_samples,
            "logmel_shape": list(logmel.shape),
            "npy_path": str(npy_path) if npy_path else None,
            "png_path": str(png_path) if png_path else None,
            "mean": float(logmel.mean()),
            "std": float(logmel.std()),
            "min": float(logmel.min()),
            "max": float(logmel.max())
        }


def extract_logmel_tensor(
    audio_path: Union[str, Path],
    sr: int = 16000,
    duration: float = 2.0
) -> np.ndarray:
    """Convenience function: returns a (64, 201) normalized Log-Mel spectrogram array."""
    processor = AudioMelPreprocessor(sample_rate=sr, duration_seconds=duration)
    waveform, _ = processor.load_audio_waveform(audio_path)
    return processor.compute_logmel(waveform)
