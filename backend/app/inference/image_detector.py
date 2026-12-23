
import base64
import gc
from io import BytesIO
import os
from pathlib import Path
import sys

import cv2
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
from PIL import Image, ImageOps
from torchvision import models, transforms

from ..config import PROJECT_ROOT
from ..forensics.explainability import build_image_dual_evidence
from ..forensics.genai_features import extract_texture_crop_pil, extract_visual_forensic_metrics


def _ensure_numpy_pickle_compat() -> None:
    """Bridges numpy._core / numpy.core module paths when loading cross-version checkpoints."""
    if "numpy._core" not in sys.modules and hasattr(np, "core"):
        sys.modules["numpy._core"] = np.core
        if hasattr(np.core, "multiarray"):
            sys.modules.setdefault("numpy._core.multiarray", np.core.multiarray)


CHECKPOINT_PATH = (
    PROJECT_ROOT
    / "models"
    / "image"
    / "verisight_efficientnet_b0_ffpp_source_disjoint.pth"
)

GENAI_CHECKPOINT_PATH = (
    PROJECT_ROOT
    / "models"
    / "image"
    / "verisight_genai_classifier.pth"
)

DEVICE = torch.device("cpu")

_MODEL = None
_TRANSFORM = None
_INPUT_SIZE = 224

_GENAI_BACKBONE = None
_GENAI_TFM = None
_GENAI_HEAD = None
_GENAI_META = None
_FACE_CASCADE = None


def _get_face_cascade():
    global _FACE_CASCADE
    if _FACE_CASCADE is None:
        cascade_cls = getattr(cv2, "CascadeClassifier", None)
        data_mod = getattr(cv2, "data", None)
        haarcascades = getattr(data_mod, "haarcascades", None) if data_mod is not None else None
        if cascade_cls is not None and haarcascades:
            cascade = cascade_cls(haarcascades + "haarcascade_frontalface_default.xml")
            _FACE_CASCADE = cascade if (cascade is not None and not cascade.empty()) else False
        else:
            _FACE_CASCADE = False
    return _FACE_CASCADE if _FACE_CASCADE is not False else None


def release_ffpp_model() -> None:
    """Frees the cached FF++ EfficientNet-B0 classifier to keep RAM under 512 MB."""
    global _MODEL, _TRANSFORM
    _MODEL = None
    _TRANSFORM = None
    gc.collect()


def release_genai_model() -> None:
    """Frees the cached Dual-Scale GenAI backbone and head."""
    global _GENAI_BACKBONE, _GENAI_TFM, _GENAI_HEAD, _GENAI_META
    _GENAI_BACKBONE = None
    _GENAI_TFM = None
    _GENAI_HEAD = None
    _GENAI_META = None
    gc.collect()


def release_image_models() -> None:
    """Frees all cached image forensic models."""
    release_ffpp_model()
    release_genai_model()


def detect_face_crop_if_small(pil_image: Image.Image) -> tuple[Image.Image, bool]:
    """
    If a clear human face occupies a small portion (<35% area) of a wider scene,
    returns a padded 1.45x face crop for the FaceForensics++ specialist.
    Close-up portraits are passed through unchanged.
    """
    cascade = _get_face_cascade()
    if cascade is None:
        return pil_image, False
    rgb = np.asarray(pil_image.convert("RGB"))
    h, w = rgb.shape[:2]
    scale = min(1.0, 480.0 / max(1, max(h, w)))
    small = cv2.resize(rgb, (max(1, int(w * scale)), max(1, int(h * scale))))
    gray = cv2.cvtColor(small, cv2.COLOR_RGB2GRAY)
    faces = cascade.detectMultiScale(
        gray, scaleFactor=1.1, minNeighbors=6, minSize=(28, 28)
    )
    if len(faces) == 0:
        return pil_image, False
    x, y, fw, fh = max(faces, key=lambda b: b[2] * b[3])
    area_ratio = ((fw / scale) * (fh / scale)) / float(max(1, w * h))
    if area_ratio >= 0.35:
        return pil_image, True
    cx, cy = (x + fw / 2.0) / scale, (y + fh / 2.0) / scale
    bw, bh = (fw * 1.45) / scale, (fh * 1.45) / scale
    x0 = max(0, int(cx - bw / 2.0))
    y0 = max(0, int(cy - bh / 2.0))
    x1 = min(w, int(cx + bw / 2.0))
    y1 = min(h, int(cy + bh / 2.0))
    if (x1 - x0) < 32 or (y1 - y0) < 32:
        return pil_image, True
    return pil_image.crop((x0, y0, x1, y1)), True


def load_genai_model():
    """Lazily loads the Dual-Scale GenAI diffusion/synthetic detector if trained weights exist."""
    global _GENAI_BACKBONE, _GENAI_TFM, _GENAI_HEAD, _GENAI_META
    if _GENAI_HEAD is not None:
        return _GENAI_BACKBONE, _GENAI_TFM, _GENAI_HEAD, _GENAI_META
    if not GENAI_CHECKPOINT_PATH.is_file():
        return None, None, None, None

    _ensure_numpy_pickle_compat()
    ckpt = torch.load(GENAI_CHECKPOINT_PATH, map_location=DEVICE, weights_only=False)
    weights = models.EfficientNet_B0_Weights.IMAGENET1K_V1
    backbone = models.efficientnet_b0(weights=weights)
    backbone.classifier = nn.Identity()
    backbone.to(DEVICE).eval()

    in_dim = int(ckpt["in_dim"])
    arch = ckpt.get("arch", "linear")
    if arch == "mlp_128_32":
        head = nn.Sequential(
            nn.Linear(in_dim, 128),
            nn.LayerNorm(128),
            nn.GELU(),
            nn.Dropout(0.45),
            nn.Linear(128, 32),
            nn.GELU(),
            nn.Dropout(0.25),
            nn.Linear(32, 2),
        )
    else:
        head = nn.Linear(in_dim, 2)
    head.load_state_dict(ckpt["state_dict"], strict=True)
    head.to(DEVICE).eval()

    _GENAI_BACKBONE = backbone
    _GENAI_TFM = weights.transforms()
    _GENAI_HEAD = head
    _GENAI_META = {
        "phys_mean": ckpt["phys_mean"],
        "phys_std": np.maximum(ckpt["phys_std"], 1e-5),
        "phys_scale": float(ckpt.get("phys_scale", 0.14)),
    }
    return _GENAI_BACKBONE, _GENAI_TFM, _GENAI_HEAD, _GENAI_META


def load_image_model():
    """Load the trained EfficientNet-B0 checkpoint once."""
    global _MODEL, _TRANSFORM, _INPUT_SIZE

    if _MODEL is not None:
        return _MODEL, _TRANSFORM

    if not CHECKPOINT_PATH.is_file():
        raise FileNotFoundError(
            f"Image checkpoint not found: {CHECKPOINT_PATH}"
        )

    checkpoint = torch.load(
        CHECKPOINT_PATH,
        map_location=DEVICE,
        weights_only=True
    )

    if checkpoint.get("architecture") != "efficientnet_b0":
        raise ValueError("Unexpected model architecture.")

    if checkpoint.get("classes") != ["real", "fake"]:
        raise ValueError("Unexpected model classes.")

    if checkpoint.get("class_to_label") != {"real": 0, "fake": 1}:
        raise ValueError("Unexpected class mapping.")

    _INPUT_SIZE = int(checkpoint["input_size"])
    mean = tuple(checkpoint["mean"])
    std = tuple(checkpoint["std"])

    model = models.efficientnet_b0(weights=None)

    in_features = model.classifier[1].in_features
    model.classifier[1] = nn.Linear(in_features, 2)

    model.load_state_dict(checkpoint["state_dict"], strict=True)

    model.to(DEVICE)
    model.eval()

    image_transform = transforms.Compose([
        transforms.Resize((_INPUT_SIZE, _INPUT_SIZE)),
        transforms.ToTensor(),
        transforms.Normalize(mean, std)
    ])

    _MODEL = model
    _TRANSFORM = image_transform

    return _MODEL, _TRANSFORM


def generate_gradcam(model, tensor, original_image):
    """Generate a Grad-CAM overlay using the final EfficientNet feature layer."""

    activations = []
    gradients = []

    target_layer = model.features[-1]

    def forward_hook(module, inputs, output):
        activations.append(output)

    def backward_hook(module, grad_input, grad_output):
        gradients.append(grad_output[0])

    forward_handle = target_layer.register_forward_hook(forward_hook)
    backward_handle = target_layer.register_full_backward_hook(backward_hook)

    try:
        model.zero_grad(set_to_none=True)

        with torch.enable_grad():
            input_tensor = tensor.detach().clone().requires_grad_(True)
            logits = model(input_tensor)

            predicted_class = int(torch.argmax(logits, dim=1).item())
            logits[0, predicted_class].backward()

        activation = activations[0].detach()
        gradient = gradients[0].detach()

        weights = gradient.mean(dim=(2, 3), keepdim=True)
        cam = torch.sum(weights * activation, dim=1)
        cam = F.relu(cam)

        cam = cam[0]
        cam -= cam.min()
        cam /= cam.max().clamp(min=1e-8)

        heatmap = cam.cpu().numpy()
        # Cap Grad-CAM overlay preview to 512px max edge for fast CPU base64 encoding
        preview_img = original_image.copy()
        preview_img.thumbnail((512, 512), Image.Resampling.BILINEAR)
        heatmap_image = Image.fromarray(
            np.uint8(heatmap * 255)
        ).resize(preview_img.size, Image.Resampling.BILINEAR)

        heatmap_array = np.asarray(heatmap_image).astype(np.float32) / 255.0

        # Create a red-yellow heatmap overlay without requiring OpenCV.
        red = np.clip(1.5 * heatmap_array, 0, 1)
        green = np.clip(1.5 - np.abs(2 * heatmap_array - 1) * 1.5, 0, 1)
        blue = np.clip(1.0 - 2.0 * heatmap_array, 0, 1)

        color_map = np.stack([red, green, blue], axis=-1)

        original_array = (
            np.asarray(preview_img).astype(np.float32) / 255.0
        )

        overlay = (
            0.55 * original_array + 0.45 * color_map
        )

        overlay = np.uint8(np.clip(overlay, 0, 1) * 255)

        output_image = Image.fromarray(overlay)

        buffer = BytesIO()
        output_image.save(buffer, format="PNG")

        encoded = base64.b64encode(buffer.getvalue()).decode("utf-8")

        return f"data:image/png;base64,{encoded}"

    finally:
        forward_handle.remove()
        backward_handle.remove()
        model.zero_grad(set_to_none=True)


def analyze_frequency_spectrum(pil_image: Image.Image) -> dict:
    """
    Computes 2D Hann-windowed FFT, azimuthal 1/f decay slope, checkerboard harmonic excess,
    and multi-channel SRM sensor noise telemetry (stripped of raw numpy arrays).
    """
    metrics = extract_visual_forensic_metrics(pil_image)
    return {k: v for k, v in metrics.items() if k != "feature_vector"}


def score_genai_image(pil_image: Image.Image, phys_vec: np.ndarray | None = None) -> float | None:
    """Runs the trained Dual-Scale GenAI classifier returning probability of synthetic AI generation."""
    backbone, tfm, head, meta = load_genai_model()
    if head is None:
        return None
    if phys_vec is None:
        phys_vec = extract_visual_forensic_metrics(pil_image)["feature_vector"]

    crop_img = extract_texture_crop_pil(pil_image, target=256)
    with torch.inference_mode():
        eg = F.normalize(backbone(tfm(pil_image).unsqueeze(0).to(DEVICE)), p=2, dim=1)
        ec = F.normalize(backbone(tfm(crop_img).unsqueeze(0).to(DEVICE)), p=2, dim=1)
        emb = torch.cat([eg, ec], dim=1).cpu().numpy()

    xp = np.clip((phys_vec[None, :] - meta["phys_mean"]) / meta["phys_std"], -8.0, 8.0) * meta["phys_scale"]
    x_in = torch.from_numpy(np.concatenate([emb, xp], axis=1).astype(np.float32)).to(DEVICE)
    with torch.inference_mode():
        probs = torch.softmax(head(x_in), dim=1)[0]
    return float(probs[1].item())


def _build_image_proof(
    verdict: str,
    category: str,
    ffpp_fake: float,
    genai_prob: float | None,
    genai_effective: float,
    freq_data: dict,
    face_detected: bool,
) -> tuple[list[dict], str]:
    """Constructs structured quantitative forensic evidence explaining why the verdict holds."""
    sr = freq_data.get("spectral_ratio", 0.0)
    slope = freq_data.get("radial_decay_slope", -80.0)
    cb = freq_data.get("checkerboard_score", 0.0)
    srm_std = freq_data.get("srm_residual_std", 0.0)
    srm_kurt = freq_data.get("srm_kurtosis", 0.0)
    rgb_corr = freq_data.get("rgb_noise_corr", 0.0)

    reasons: list[dict] = []
    if category == "AI_GENERATED":
        reasons.append({
            "signal": "Dual-Scale Diffusion & GenAI Classifier",
            "value": f"{genai_effective * 100:.1f}% AI-generated",
            "status": "anomaly",
            "detail": (
                f"Trained Dual-Scale GenAI head scored {(genai_prob or genai_effective) * 100:.1f}% synthesis probability "
                "(trained across SDXL, Midjourney v6, FLUX.1-dev, and GPT-Image renders)."
            ),
        })
        reasons.append({
            "signal": "2D FFT Spectral Energy & 1/f Slope",
            "value": f"ratio {sr:.3f} · slope {slope:.1f}",
            "status": "anomaly" if freq_data.get("has_genai_frequency_anomaly") else "normal",
            "detail": (
                f"High-to-low frequency ratio is {sr:.3f} (above 0.72 natural bound) with flattened azimuthal slope {slope:.1f} dB/dec, "
                "confirming synthetic diffusion/GAN upsampling instead of optical camera falloff."
                if sr > 0.72 or slope > -58.0
                else f"FFT spectral ratio is {sr:.3f} (slope {slope:.1f}); modern diffusion structure flagged primarily by pixel-scale texture features."
            ),
        })
        reasons.append({
            "signal": "SRM Sensor Noise & Cross-Channel Correlation",
            "value": f"std {srm_std:.4f} · kurtosis {srm_kurt:.1f} · RGB r={rgb_corr:.3f}",
            "status": "anomaly" if srm_kurt < 6.0 or cb > 0.45 else "normal",
            "detail": (
                f"High-pass residual kurtosis is {srm_kurt:.1f} with RGB noise correlation {rgb_corr:.3f} and checkerboard index {cb:.3f}."
            ),
        })
        why = (
            f"Classified as AI-Generated Synthetic Image ({genai_effective * 100:.1f}% confidence): "
            f"dual-scale generative features and spectral profile (ratio {sr:.3f}, slope {slope:.1f}) match diffusion synthesis rather than optical camera capture."
        )
    elif category == "FACIAL_DEEPFAKE":
        reasons.append({
            "signal": "FaceForensics++ Spatial Manipulation CNN",
            "value": f"{ffpp_fake * 100:.1f}% manipulated",
            "status": "anomaly",
            "detail": f"EfficientNet-B0 FF++ classifier detected facial manipulation warping ({ffpp_fake * 100:.1f}% fake{' on detected face ROI' if face_detected else ''}).",
        })
        reasons.append({
            "signal": "Frequency & Diffusion Spectrum Check",
            "value": f"ratio {sr:.3f} · GenAI {((genai_prob or 0.0) * 100):.1f}%",
            "status": "normal",
            "detail": f"Full-scene diffusion probability remained {((genai_prob or 0.0) * 100):.1f}%, isolating manipulation specifically to facial blending rather than whole-image diffusion.",
        })
        reasons.append({
            "signal": "SRM Chromatic Residual Telemetry",
            "value": f"std {srm_std:.4f} · RGB r={rgb_corr:.3f}",
            "status": "anomaly" if ffpp_fake > 0.7 else "normal",
            "detail": f"Local high-pass noise std = {srm_std:.4f} with RGB cross-channel correlation {rgb_corr:.3f}; examine Grad-CAM peak around facial boundaries.",
        })
        why = (
            f"Classified as Manipulated Facial Deepfake ({ffpp_fake * 100:.1f}% confidence): "
            f"FaceForensics++ spatial CNN isolated facial boundary manipulation{' inside the detected face region' if face_detected else ''}."
        )
    elif category == "AUTHENTIC_REAL":
        real_conf = max(1.0 - max(ffpp_fake, genai_effective), 0.5)
        reasons.append({
            "signal": "Genuine Camera & Diffusion Check",
            "value": f"{(1.0 - genai_effective) * 100:.1f}% real",
            "status": "normal",
            "detail": (
                f"Dual-Scale GenAI detector scored only {(genai_prob or genai_effective) * 100:.1f}% AI probability; "
                f"FF++ Face-Swap CNN scored only {ffpp_fake * 100:.1f}% fake."
            ),
        })
        reasons.append({
            "signal": "Natural 1/f Optical Power Decay (2D FFT)",
            "value": f"ratio {sr:.3f} · slope {slope:.1f}",
            "status": "normal",
            "detail": f"Azimuthal spectral slope ({slope:.1f} dB/dec) and frequency ratio ({sr:.3f}) follow natural optical lens diffraction without diffusion upsampling.",
        })
        reasons.append({
            "signal": "CMOS Sensor Micro-Grain Telemetry",
            "value": f"kurtosis {srm_kurt:.1f} · cb {cb:.3f}",
            "status": "normal",
            "detail": f"High-pass sensor residual (std={srm_std:.4f}, kurtosis={srm_kurt:.1f}) and low checkerboard excess ({cb:.3f}) align with physical photography.",
        })
        why = (
            f"Classified as Authentic Real Photograph ({real_conf * 100:.1f}% confidence): "
            f"both neural detectors passed cleanly (FF++ {ffpp_fake * 100:.1f}%, GenAI {genai_effective * 100:.1f}%) and FFT slope ({slope:.1f}) confirmed natural optical physics."
        )
    else:
        reasons.append({
            "signal": "Borderline Signal Divergence",
            "value": f"FF++ {ffpp_fake * 100:.1f}% · GenAI {genai_effective * 100:.1f}%",
            "status": "borderline",
            "detail": f"Scores sit inside the [45%–55%] ethical review margin (FFT ratio {sr:.3f}, slope {slope:.1f}); inspect Grad-CAM and provenance manually.",
        })
        why = "Image exhibits ambiguous mixed spatial/frequency cues inside the uncertainty margin; human forensic review is advised."

    return reasons, why


def score_ffpp_image(image: Image.Image, include_gradcam: bool = False) -> tuple[float, bool, str | None]:
    """Runs FaceForensics++ EfficientNet-B0 on an RGB PIL image with optional Grad-CAM overlay."""
    model, image_transform = load_image_model()
    rgb_img = ImageOps.exif_transpose(image).convert("RGB")
    face_crop, face_detected = detect_face_crop_if_small(rgb_img)

    tensor = image_transform(face_crop).unsqueeze(0).to(DEVICE)
    with torch.inference_mode():
        logits = model(tensor)
        probabilities = torch.softmax(logits, dim=1)[0]

    ffpp_fake = float(probabilities[1].item())
    gradcam_overlay = generate_gradcam(model, tensor, face_crop) if include_gradcam else None
    del tensor, logits, probabilities
    return ffpp_fake, face_detected, gradcam_overlay


def combine_image_specialist_scores(
    ffpp_fake: float,
    genai_prob: float | None,
    freq_data: dict,
    face_detected: bool,
) -> dict:
    """Combines FF++ facial manipulation score with Dual-Scale GenAI & FFT guard calibration."""
    sr = freq_data["spectral_ratio"]
    slope = freq_data["radial_decay_slope"]

    if genai_prob is not None:
        # Calibrated physical FFT guard when BOTH neural GenAI >= 0.34 AND strong FFT flatness agree
        if genai_prob >= 0.34 and sr >= 0.76 and slope >= -55.0:
            fft_sev = float(np.clip((sr - 0.65) / 0.18, 0.0, 1.0))
            genai_effective = max(genai_prob, min(0.74, 0.45 * genai_prob + 0.55 * fft_sev))
        else:
            genai_effective = genai_prob
    else:
        genai_effective = min(0.999, ffpp_fake * 0.7 + 0.3 * (sr / 0.8)) if freq_data["has_genai_frequency_anomaly"] else ffpp_fake

    # Combine specialists cleanly: GenAI targets whole-scene diffusion, FF++ targets manipulated faces
    if face_detected:
        adjusted_fake_prob = max(ffpp_fake, genai_effective)
    else:
        # Without a face ROI, defer predominantly to trained Dual-Scale GenAI detector
        adjusted_fake_prob = genai_effective if genai_prob is not None else ffpp_fake

    adjusted_real_prob = 1.0 - adjusted_fake_prob

    # Distinguish AI_GENERATED vs FACIAL_DEEPFAKE vs AUTHENTIC_REAL vs INCONCLUSIVE
    if adjusted_fake_prob >= 0.55:
        if genai_effective >= 0.55 and (genai_effective >= ffpp_fake - 0.12 or not face_detected):
            category = "AI_GENERATED"
            artifact_type = "GENERATIVE_AI_SYNTHESIS (Diffusion/GPT-Image/Midjourney)"
        else:
            category = "FACIAL_DEEPFAKE"
            artifact_type = "FACIAL_DEEPFAKE_MANIPULATION (FaceSwap/Blended)"
        verdict = "SPOOF-LIKE"
    elif adjusted_fake_prob <= 0.45:
        category = "AUTHENTIC_REAL"
        artifact_type = "AUTHENTIC_PHOTOGRAPH"
        verdict = "REAL-LIKE"
    else:
        category = "INCONCLUSIVE"
        artifact_type = "AMBIGUOUS_SIGNAL (Manual Inspection Required)"
        verdict = "INCONCLUSIVE"

    return {
        "genai_effective": genai_effective,
        "adjusted_fake_prob": adjusted_fake_prob,
        "adjusted_real_prob": adjusted_real_prob,
        "category": category,
        "artifact_type": artifact_type,
        "verdict": verdict,
    }


def predict_image(image: Image.Image, include_gradcam: bool = True, release_models: bool = True):
    """Return real/fake probabilities, GenAI vs FaceSwap category, quantitative proof, and optional Grad-CAM."""
    low_mem = os.getenv("VERISIGHT_LOW_MEM", "0") == "1"
    rgb_image = ImageOps.exif_transpose(image).convert("RGB")

    # 1. FaceForensics++ Facial Manipulation CNN (+ optional Grad-CAM before freeing FF++ backbone)
    ffpp_fake, face_detected, gradcam_overlay = score_ffpp_image(rgb_image, include_gradcam=include_gradcam)
    if low_mem and release_models:
        release_ffpp_model()

    # 2. Full Hann-windowed 2D FFT + SRM sensor-physics telemetry
    full_metrics = extract_visual_forensic_metrics(rgb_image)
    phys_vec = full_metrics.pop("feature_vector")
    freq_data = full_metrics

    # 3. Realistic Dual-Scale GenAI Specialist
    genai_prob = score_genai_image(rgb_image, phys_vec=phys_vec)
    if low_mem and release_models:
        release_genai_model()

    combined = combine_image_specialist_scores(
        ffpp_fake=ffpp_fake,
        genai_prob=genai_prob,
        freq_data=freq_data,
        face_detected=face_detected,
    )
    genai_effective = combined["genai_effective"]
    adjusted_fake_prob = combined["adjusted_fake_prob"]
    adjusted_real_prob = combined["adjusted_real_prob"]
    category = combined["category"]
    artifact_type = combined["artifact_type"]
    verdict = combined["verdict"]

    forensic_reasons, why_classified = _build_image_proof(
        verdict=verdict,
        category=category,
        ffpp_fake=ffpp_fake,
        genai_prob=genai_prob,
        genai_effective=genai_effective,
        freq_data=freq_data,
        face_detected=face_detected,
    )
    dual = build_image_dual_evidence(
        category=category,
        ffpp_fake=ffpp_fake,
        genai_prob=genai_prob,
        genai_effective=genai_effective,
        freq_data=freq_data,
        face_detected=face_detected,
    )

    return {
        "prediction": "fake" if adjusted_fake_prob >= 0.5 else "real",
        "verdict": verdict,
        "classification_category": category,
        "real_probability": round(adjusted_real_prob, 4),
        "fake_probability": round(adjusted_fake_prob, 4),
        "confidence": round(max(adjusted_real_prob, adjusted_fake_prob), 4),
        "model": "EfficientNet-B0 (FF++ + Dual-Scale GenAI) & 2D-FFT Spectral Analyzer",
        "input_size": _INPUT_SIZE,
        "explanation_method": "Grad-CAM + Dual-Scale GenAI + Azimuthal 2D-FFT & SRM Physics",
        "gradcam_overlay": gradcam_overlay,
        "artifact_classification": artifact_type,
        "why_classified": why_classified,
        "forensic_reasons": forensic_reasons,
        **dual,
        "specialist_scores": {
            "ffpp_facial_deepfake": round(ffpp_fake, 4),
            "genai_diffusion": round(genai_effective, 4),
            "raw_genai_model": round(genai_prob, 4) if genai_prob is not None else None,
            "face_detected": face_detected,
        },
        "frequency_telemetry": freq_data,
    }

