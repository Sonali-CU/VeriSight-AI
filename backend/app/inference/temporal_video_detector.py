
import gc
import os
from pathlib import Path
import threading

import cv2
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
import torchvision.models as models
from PIL import Image

from .image_detector import detect_face_crop_if_small, release_genai_model, score_genai_image
from ..forensics.explainability import build_video_dual_evidence
from ..forensics.genai_features import extract_visual_forensic_metrics


# ============================================================
# CONFIGURATION
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[3]

IMAGE_CHECKPOINT_PATH = (
    PROJECT_ROOT
    / "models"
    / "image"
    / "verisight_efficientnet_b0_ffpp_source_disjoint.pth"
)

TEMPORAL_CHECKPOINT_PATH = (
    PROJECT_ROOT
    / "models"
    / "video"
    / "verisight_temporal_lstm_best.pth"
)

DEVICE = torch.device(
    "cuda" if torch.cuda.is_available() else "cpu"
)

SEQUENCE_LENGTH = 16
IMAGE_SIZE = 224
FEATURE_DIMENSION = 1280

IMAGE_MEAN = (0.485, 0.456, 0.406)
IMAGE_STD = (0.229, 0.224, 0.225)


# ============================================================
# TEMPORAL MODEL
# Must match the trained Colab architecture
# ============================================================

class TemporalLSTM(nn.Module):

    def __init__(self):
        super().__init__()

        self.projection = nn.Sequential(
            nn.Linear(1280, 256),
            nn.ReLU(),
            nn.Dropout(0.3)
        )

        self.lstm = nn.LSTM(
            input_size=256,
            hidden_size=64,
            num_layers=1,
            batch_first=True,
            bidirectional=True
        )

        self.classifier = nn.Sequential(
            nn.Dropout(0.4),
            nn.Linear(128, 1)
        )

    def forward(self, x):

        x = self.projection(x)

        x, _ = self.lstm(x)

        x = x.mean(dim=1)

        return self.classifier(x).squeeze(1)


# ============================================================
# LOAD IMAGE FEATURE EXTRACTOR
# ============================================================

def load_feature_extractor():

    if not IMAGE_CHECKPOINT_PATH.is_file():
        raise FileNotFoundError(
            f"Image checkpoint not found: {IMAGE_CHECKPOINT_PATH}"
        )

    checkpoint = torch.load(
        IMAGE_CHECKPOINT_PATH,
        map_location="cpu",
        weights_only=False
    )

    backbone = models.efficientnet_b0(weights=None)

    # Match the two-class trained checkpoint.
    backbone.classifier[1] = nn.Linear(1280, 2)

    backbone.load_state_dict(
        checkpoint["state_dict"],
        strict=True
    )

    feature_extractor = nn.Sequential(
        backbone.features,
        backbone.avgpool,
        nn.Flatten(1)
    )

    feature_extractor = feature_extractor.to(DEVICE)
    feature_extractor.eval()

    for parameter in feature_extractor.parameters():
        parameter.requires_grad = False

    mean = torch.tensor(
        checkpoint["mean"],
        dtype=torch.float32,
        device=DEVICE
    ).view(1, 3, 1, 1)

    std = torch.tensor(
        checkpoint["std"],
        dtype=torch.float32,
        device=DEVICE
    ).view(1, 3, 1, 1)

    return feature_extractor, mean, std


# ============================================================
# LOAD TEMPORAL CLASSIFIER
# ============================================================

def load_temporal_classifier():

    if not TEMPORAL_CHECKPOINT_PATH.is_file():
        raise FileNotFoundError(
            f"Temporal checkpoint not found: "
            f"{TEMPORAL_CHECKPOINT_PATH}"
        )

    checkpoint = torch.load(
        TEMPORAL_CHECKPOINT_PATH,
        map_location="cpu",
        weights_only=False
    )

    if checkpoint.get("sequence_length") != SEQUENCE_LENGTH:
        raise ValueError(
            "Checkpoint sequence length does not match inference."
        )

    if checkpoint.get("input_size") != FEATURE_DIMENSION:
        raise ValueError(
            "Checkpoint feature dimension does not match inference."
        )

    if checkpoint.get("class_to_label") != {
        "real": 0,
        "fake": 1
    }:
        raise ValueError(
            "Unexpected class mapping in temporal checkpoint."
        )

    temporal_model = TemporalLSTM()

    temporal_model.load_state_dict(
        checkpoint["model_state_dict"],
        strict=True
    )

    temporal_model = temporal_model.to(DEVICE)
    temporal_model.eval()

    feature_mean = torch.as_tensor(
        checkpoint["feature_mean"],
        dtype=torch.float32,
        device=DEVICE
    ).reshape(1, 1, FEATURE_DIMENSION)

    feature_std = torch.as_tensor(
        checkpoint["feature_std"],
        dtype=torch.float32,
        device=DEVICE
    ).reshape(1, 1, FEATURE_DIMENSION)

    if torch.any(feature_std <= 0):
        raise ValueError(
            "Invalid feature standard deviation in checkpoint."
        )

    return temporal_model, feature_mean, feature_std


# ============================================================
# LAZY THREAD-SAFE MODEL INITIALIZATION (Instant Import)
# ============================================================

_MODEL_LOCK = threading.Lock()
_FEATURE_EXTRACTOR = None
_IMAGE_MEAN_TENSOR = None
_IMAGE_STD_TENSOR = None
_TEMPORAL_MODEL = None
_FEATURE_MEAN = None
_FEATURE_STD = None


def _get_feature_extractor():
    global _FEATURE_EXTRACTOR, _IMAGE_MEAN_TENSOR, _IMAGE_STD_TENSOR
    if _FEATURE_EXTRACTOR is None:
        with _MODEL_LOCK:
            if _FEATURE_EXTRACTOR is None:
                _FEATURE_EXTRACTOR, _IMAGE_MEAN_TENSOR, _IMAGE_STD_TENSOR = load_feature_extractor()
    return _FEATURE_EXTRACTOR, _IMAGE_MEAN_TENSOR, _IMAGE_STD_TENSOR


def _get_temporal_classifier():
    global _TEMPORAL_MODEL, _FEATURE_MEAN, _FEATURE_STD
    if _TEMPORAL_MODEL is None:
        with _MODEL_LOCK:
            if _TEMPORAL_MODEL is None:
                _TEMPORAL_MODEL, _FEATURE_MEAN, _FEATURE_STD = load_temporal_classifier()
    return _TEMPORAL_MODEL, _FEATURE_MEAN, _FEATURE_STD


# ============================================================
# VIDEO FRAME EXTRACTION
# 16 consecutive frames from the centre + face ROI detection
# ============================================================

def _extract_raw_and_cropped_frames(video_path):
    """Extracts 16 consecutive middle RGB frames plus optional face-cropped ROI sequence."""
    video_path = Path(video_path)
    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened():
        raise ValueError("Unable to open uploaded video.")

    try:
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        if total_frames < SEQUENCE_LENGTH:
            raise ValueError("Video must contain at least 16 readable frames.")

        start_frame = (total_frames - SEQUENCE_LENGTH) // 2
        mid_offset = SEQUENCE_LENGTH // 2

        # Probe center frame first so we never hold all 16 full-res frames in RAM at once
        cap.set(cv2.CAP_PROP_POS_FRAMES, start_frame + mid_offset)
        ok_mid, mid_bgr = cap.read()
        if not ok_mid:
            raise ValueError("Unable to extract all 16 video frames.")
        mid_rgb = cv2.cvtColor(mid_bgr, cv2.COLOR_BGR2RGB)
        mid_pil = Image.fromarray(mid_rgb)
        crop_pil, face_detected = detect_face_crop_if_small(mid_pil)
        crop_box = None
        face_crop_applied = False

        if face_detected and crop_pil.size != mid_pil.size:
            from .image_detector import _get_face_cascade
            cascade = _get_face_cascade()
            if cascade is not None:
                h, w = mid_rgb.shape[:2]
                scale = min(1.0, 480.0 / max(1, max(h, w)))
                small = cv2.resize(mid_rgb, (max(1, int(w * scale)), max(1, int(h * scale))))
                faces = cascade.detectMultiScale(
                    cv2.cvtColor(small, cv2.COLOR_RGB2GRAY), 1.1, 6, minSize=(28, 28)
                )
                if len(faces) > 0:
                    x, y, fw, fh = max(faces, key=lambda b: b[2] * b[3])
                    cx, cy = (x + fw / 2.0) / scale, (y + fh / 2.0) / scale
                    bw, bh = (fw * 1.45) / scale, (fh * 1.45) / scale
                    x0, y0 = max(0, int(cx - bw / 2.0)), max(0, int(cy - bh / 2.0))
                    x1, y1 = min(w, int(cx + bw / 2.0)), min(h, int(cy + bh / 2.0))
                    if (x1 - x0) >= 32 and (y1 - y0) >= 32:
                        face_crop_applied = True
                        crop_box = (y0, y1, x0, x1)

        del mid_rgb, mid_pil, crop_pil, mid_bgr

        cap.set(cv2.CAP_PROP_POS_FRAMES, start_frame)
        cropped_frames = np.empty((SEQUENCE_LENGTH, IMAGE_SIZE, IMAGE_SIZE, 3), dtype=np.uint8)
        keyframe_indices = {0, mid_offset, SEQUENCE_LENGTH - 1}
        raw_rgb_frames = []

        for idx in range(SEQUENCE_LENGTH):
            success, frame = cap.read()
            if not success:
                raise ValueError("Unable to extract all 16 video frames.")
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            if idx in keyframe_indices:
                raw_rgb_frames.append(rgb)
            region = rgb[crop_box[0]:crop_box[1], crop_box[2]:crop_box[3]] if crop_box else rgb
            cropped_frames[idx] = cv2.resize(region, (IMAGE_SIZE, IMAGE_SIZE), interpolation=cv2.INTER_AREA)

        return cropped_frames, raw_rgb_frames, total_frames, face_detected, face_crop_applied
    finally:
        cap.release()


def extract_video_frames(video_path):
    """Public helper returning (16, 224, 224, 3) RGB numpy array."""
    cropped_seq, _, _, _, _ = _extract_raw_and_cropped_frames(video_path)
    return cropped_seq


# ============================================================
# TEMPORAL VIDEO PREDICTION
# ============================================================

def release_temporal_models():
    """Frees cached temporal EfficientNet + BiLSTM tensors on 512 MB low-RAM containers."""
    global _FEATURE_EXTRACTOR, _IMAGE_MEAN_TENSOR, _IMAGE_STD_TENSOR, _TEMPORAL_MODEL, _FEATURE_MEAN, _FEATURE_STD
    with _MODEL_LOCK:
        _FEATURE_EXTRACTOR = None
        _IMAGE_MEAN_TENSOR = None
        _IMAGE_STD_TENSOR = None
        _TEMPORAL_MODEL = None
        _FEATURE_MEAN = None
        _FEATURE_STD = None
    gc.collect()


def predict_temporal_video(video_path):
    feature_extractor, mean_t, std_t = _get_feature_extractor()
    temporal_model, feature_mean, feature_std = _get_temporal_classifier()

    frames, raw_rgb_frames, total_frames, face_detected, face_crop_applied = _extract_raw_and_cropped_frames(video_path)

    if frames.shape != (16, 224, 224, 3):
        raise ValueError(f"Unexpected frame sequence shape: {frames.shape}")

    x = torch.from_numpy(frames).to(DEVICE)
    x = x.permute(0, 3, 1, 2).float() / 255.0
    x = (x - mean_t) / std_t

    with torch.inference_mode():
        frame_features = torch.cat(
            [feature_extractor(x[i:i + 2]) for i in range(0, SEQUENCE_LENGTH, 2)],
            dim=0,
        )
        if frame_features.shape != (16, 1280):
            raise ValueError("Unexpected EfficientNet feature dimensions.")

        # Temporal embedding stability between consecutive frames (inter-frame coherence)
        cos_adj = F.cosine_similarity(frame_features[:-1], frame_features[1:], dim=-1)
        mean_temporal_coherence = float(cos_adj.mean().item())
        drift_std = float((1.0 - cos_adj).std().item())

        temporal_features = (frame_features.unsqueeze(0) - feature_mean) / feature_std
        logits = temporal_model(temporal_features)
        temporal_df_prob = float(torch.sigmoid(logits).item())

    del x, frames
    low_mem = os.getenv("VERISIGHT_LOW_MEM", "0") == "1"
    if low_mem:
        release_temporal_models()

    # Full-scene GenAI diffusion check on sampled raw keyframes
    genai_scores = []
    fft_ratios = []
    for pil_raw in raw_rgb_frames:
        pil_f = Image.fromarray(pil_raw)
        fm = extract_visual_forensic_metrics(pil_f)
        fv = fm.pop("feature_vector")
        fft_ratios.append(fm["spectral_ratio"])
        gp = score_genai_image(pil_f, phys_vec=fv)
        if gp is not None:
            genai_scores.append(gp)
    del raw_rgb_frames
    if low_mem:
        release_genai_model()

    genai_prob = float(np.mean(genai_scores)) if genai_scores else 0.0
    mean_fft_ratio = float(np.mean(fft_ratios)) if fft_ratios else 0.6

    # Combine specialist signals cleanly:
    # - FaceSwap deepfakes trigger Temporal BiLSTM
    # - AI-Generated synthetic videos (Midjourney/Sora) trigger Dual-Scale GenAI
    if genai_prob >= 0.65 and genai_prob >= temporal_df_prob:
        fake_probability = max(temporal_df_prob, genai_prob)
    elif not face_detected and genai_scores:
        fake_probability = max(temporal_df_prob * 0.5 + genai_prob * 0.5, genai_prob if genai_prob >= 0.5 else temporal_df_prob)
    else:
        fake_probability = temporal_df_prob

    real_probability = 1.0 - fake_probability

    if fake_probability >= 0.54:
        verdict = "SPOOF-LIKE"
        prediction = "FAKE"
        if genai_prob >= 0.62 and (genai_prob >= temporal_df_prob - 0.05 or not face_detected):
            category = "AI_GENERATED"
        else:
            category = "FACIAL_DEEPFAKE"
    elif fake_probability <= 0.45:
        verdict = "REAL-LIKE"
        prediction = "REAL"
        category = "AUTHENTIC_REAL"
    else:
        verdict = "INCONCLUSIVE"
        prediction = "INCONCLUSIVE"
        category = "INCONCLUSIVE"

    confidence = max(fake_probability, real_probability)

    # Build quantitative forensic reasons
    reasons = [
        {
            "signal": "16-Frame Temporal BiLSTM Sequence",
            "value": f"{temporal_df_prob * 100:.1f}% deepfake",
            "status": "anomaly" if temporal_df_prob >= 0.5 else "normal",
            "detail": (
                f"Bidirectional LSTM over 1280-dim frame embeddings {'flagged temporal boundary flicker' if temporal_df_prob >= 0.5 else 'verified stable facial continuity'} "
                f"({'with automated face ROI crop' if face_crop_applied else 'portrait/full frame'}; cosine coherence={mean_temporal_coherence:.3f}, drift std={drift_std:.4f})."
            ),
        },
        {
            "signal": "Dual-Scale Generative Video Probe",
            "value": f"{genai_prob * 100:.1f}% AI-generated",
            "status": "anomaly" if genai_prob >= 0.55 else "normal",
            "detail": (
                f"Frame texture & diffusion probe averaged {genai_prob * 100:.1f}% synthetic probability with mean FFT ratio {mean_fft_ratio:.3f}."
            ),
        },
        {
            "signal": "Inter-Frame Optical/Feature Stability",
            "value": f"coherence {mean_temporal_coherence:.3f}",
            "status": "anomaly" if drift_std > 0.06 else "normal",
            "detail": (
                f"Consecutive frame similarity averaged {mean_temporal_coherence:.3f} across {SEQUENCE_LENGTH} consecutive frames (total video frames: {total_frames})."
            ),
        },
    ]

    if category == "AI_GENERATED":
        why = (
            f"Classified as AI-Generated Video ({fake_probability * 100:.1f}% confidence): "
            f"frame diffusion signatures ({genai_prob * 100:.1f}%) and spectral ratio ({mean_fft_ratio:.3f}) matched synthetic video generation."
        )
    elif category == "FACIAL_DEEPFAKE":
        why = (
            f"Classified as Manipulated Deepfake Video ({fake_probability * 100:.1f}% confidence): "
            f"Temporal BiLSTM detected inter-frame facial warping ({temporal_df_prob * 100:.1f}% deepfake; coherence={mean_temporal_coherence:.3f})."
        )
    elif category == "AUTHENTIC_REAL":
        why = (
            f"Classified as Authentic Real Video ({real_probability * 100:.1f}% confidence): "
            f"both Temporal BiLSTM ({temporal_df_prob * 100:.1f}%) and GenAI frame analysis ({genai_prob * 100:.1f}%) confirmed natural physical motion."
        )
    else:
        why = "Temporal and frame-level forensic signals fell inside the [45%–54%] uncertainty band; inspect frame sequence manually."

    dual = build_video_dual_evidence(
        category=category,
        real_prob=real_probability,
        fake_prob=fake_probability,
        temporal_df_prob=temporal_df_prob,
        genai_prob=genai_prob,
        coherence=mean_temporal_coherence,
        fft_ratio=mean_fft_ratio,
        face_detected=face_detected,
        frames_count=SEQUENCE_LENGTH,
    )

    return {
        "prediction": prediction,
        "verdict": verdict,
        "classification_category": category,
        "real_probability": round(real_probability, 6),
        "fake_probability": round(fake_probability, 6),
        "confidence": round(confidence, 6),
        "temporal_deepfake_probability": round(temporal_df_prob, 6),
        "genai_probability": round(genai_prob, 6),
        "temporal_coherence": round(mean_temporal_coherence, 4),
        "face_detected": face_detected,
        "face_crop_applied": face_crop_applied,
        "frames_analyzed": SEQUENCE_LENGTH,
        "total_video_frames": total_frames,
        "why_classified": why,
        "forensic_reasons": reasons,
        **dual,
        "model": "EfficientNet-B0 + BiLSTM + GenAI Temporal Analyzer",
        "analysis_method": "Temporal feature sequence & GenAI diffusion classification",
        "device": str(DEVICE),
    }
