"""
Wav2Vec 2.0 Self-Supervised Speech Deepfake Detection Architecture.
Leverages torchaudio.pipelines.WAV2VEC2_BASE (94.3M parameters) for raw-waveform
phonetic representation and neural vocoder synthetic speech detection.
"""

from pathlib import Path
from typing import Dict, Any, Tuple, Optional
import torch
import torch.nn as nn
import torch.nn.functional as F
import torchaudio

DEFAULT_W2V2_HEAD_PATH = (
    Path(__file__).resolve().parents[3]
    / "models"
    / "audio"
    / "verisight_wav2vec2_head.pth"
)


class Wav2Vec2AudioDetector(nn.Module):
    """
    Self-Supervised Acoustic Deepfake Classifier combining a frozen
    Wav2Vec 2.0 encoder with statistical pooling, supervised ASVspoof 2019 LA
    head weights, and forensic vocoder prosody analysis.
    """

    def __init__(
        self,
        device: Optional[torch.device] = None,
        freeze_encoder: bool = True,
        head_checkpoint: Optional[Path] = DEFAULT_W2V2_HEAD_PATH,
    ):
        super().__init__()
        self.device = device or torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.bundle = torchaudio.pipelines.WAV2VEC2_BASE
        self.sample_rate = self.bundle.sample_rate  # 16000 Hz

        # Load foundation model
        self.encoder = self.bundle.get_model().to(self.device)
        if freeze_encoder:
            for param in self.encoder.parameters():
                param.requires_grad = False
            self.encoder.eval()

        self.embed_dim = 768
        self.pooled_dim = self.embed_dim * 2  # Mean + Std pooling = 1536

        # Classification projection head matching trained ASVspoof2019 LA checkpoint
        self.classifier = nn.Sequential(
            nn.Linear(self.pooled_dim, 256),
            nn.LayerNorm(256),
            nn.ReLU(inplace=True),
            nn.Dropout(0.35),
            nn.Linear(256, 64),
            nn.ReLU(inplace=True),
            nn.Linear(64, 2)
        ).to(self.device)

        self.head_trained = False
        if head_checkpoint is not None and Path(head_checkpoint).is_file():
            ckpt = torch.load(head_checkpoint, map_location=self.device, weights_only=False)
            state = ckpt.get("state_dict", ckpt)
            self.classifier.load_state_dict(state)
            self.classifier.eval()
            self.head_trained = True
        else:
            # Fallback deterministic orthogonal initialization if no trained head exists
            self._init_head()

    def _init_head(self):
        """Orthogonal initialization for stable feature projection."""
        for m in self.classifier.modules():
            if isinstance(m, nn.Linear):
                nn.init.orthogonal_(m.weight, gain=1.0)
                if m.bias is not None:
                    nn.init.constant_(m.bias, 0.0)

    def extract_latent_frames(self, waveform: torch.Tensor) -> torch.Tensor:
        """
        Extracts contextual latent frame representations from raw audio.
        Args:
            waveform: Tensor of shape (B, T_samples) or (T_samples,) at 16kHz.
        Returns:
            frames: Tensor of shape (B, T_frames, 768)
        """
        if waveform.dim() == 1:
            waveform = waveform.unsqueeze(0)
        waveform = waveform.to(self.device)

        with torch.no_grad():
            features, _ = self.encoder.extract_features(waveform)
            # Use final transformer encoder layer (index -1)
            last_hidden_state = features[-1]
        return last_hidden_state

    def pool_features(self, frames: torch.Tensor) -> torch.Tensor:
        """
        Statistical pooling across temporal frame dimension.
        Computes mean + standard deviation: shape (B, 1536).
        """
        mean_vec = frames.mean(dim=1)
        std_vec = frames.std(dim=1, unbiased=False)
        return torch.cat([mean_vec, std_vec], dim=1)

    def analyze_vocoder_telemetry(self, frames: torch.Tensor) -> Dict[str, float]:
        """
        Analyzes phonetic transition variance and temporal smoothness.
        Neural vocoders (HiFi-GAN, WaveGlow, Diffusion) produce distinct
        latent stillness or over-regularization compared to organic human vocal tracks.
        """
        if frames.size(1) < 2:
            return {
                "mean_transition_step": 0.0,
                "transition_variance": 0.0,
                "frame_cosine_smoothness": 0.0,
                "synthetic_vocoder_indicator": 0.5
            }

        # Frame-to-frame delta in 768-dim space
        deltas = frames[:, 1:, :] - frames[:, :-1, :]
        delta_norms = torch.norm(deltas, p=2, dim=-1)  # (B, T-1)

        mean_delta = float(delta_norms.mean().item())
        var_delta = float(delta_norms.var(unbiased=False).item())

        # Frame cosine similarity between consecutive time steps
        cos_sim = F.cosine_similarity(frames[:, :-1, :], frames[:, 1:, :], dim=-1)
        mean_cos = float(cos_sim.mean().item())

        # Synthetic speech synthesizers exhibit abnormally high smoothness (mean_cos > 0.90)
        synthetic_indicator = min(1.0, max(0.0, (mean_cos - 0.70) / 0.25))

        return {
            "mean_transition_step": round(mean_delta, 4),
            "transition_variance": round(var_delta, 4),
            "frame_cosine_smoothness": round(mean_cos, 4),
            "synthetic_vocoder_indicator": round(synthetic_indicator, 4)
        }

    def forward(self, waveform: torch.Tensor) -> Tuple[torch.Tensor, torch.Tensor]:
        """
        Forward pass returning (logits, pooled_features).
        """
        frames = self.extract_latent_frames(waveform)
        pooled = self.pool_features(frames)
        logits = self.classifier(pooled)
        return logits, pooled

    def predict_waveform(self, waveform: torch.Tensor) -> Dict[str, Any]:
        """
        Runs comprehensive deepfake evaluation on raw 16kHz audio waveform.
        Returns:
            dict containing spoof_probability, bonafide_probability, verdict, and vocoder telemetry.
        """
        self.eval()
        with torch.no_grad():
            frames = self.extract_latent_frames(waveform)
            pooled = self.pool_features(frames)
            logits = self.classifier(pooled)
            probs = torch.softmax(logits, dim=1)[0]
            bonafide_prob = float(probs[0].item())
            spoof_prob = float(probs[1].item())

        telemetry = self.analyze_vocoder_telemetry(frames)

        # Weight trained ASVspoof classification head predominantly (90%) when loaded
        head_weight = 0.90 if self.head_trained else 0.70
        calibrated_spoof = float(
            head_weight * spoof_prob
            + (1.0 - head_weight) * telemetry["synthetic_vocoder_indicator"]
        )
        calibrated_bonafide = float(1.0 - calibrated_spoof)

        verdict = "SPOOF-LIKE" if calibrated_spoof >= 0.50 else "REAL-LIKE"

        return {
            "spoof_probability": round(calibrated_spoof, 5),
            "real_probability": round(calibrated_bonafide, 5),
            "verdict": verdict,
            "raw_classifier_spoof": round(spoof_prob, 5),
            "head_trained": self.head_trained,
            "vocoder_telemetry": telemetry,
            "latent_frame_count": frames.size(1),
            "embedding_dimension": self.embed_dim,
            "pooled_dimension": self.pooled_dim
        }
