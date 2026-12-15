"""
Physical & Frequency-Domain Image Forensics Feature Extractor
=============================================================
Computes fast, explainable frequency and sensor-noise forensics for any PIL Image:
  1. 2D FFT high/low spectral ratio, radial 1/f power-law slope, and true
     periodic checkerboard / grid-peak spike score.
  2. Multi-channel SRM-style high-pass noise residual statistics (std, kurtosis,
     cross-channel RGB noise correlation, chroma-to-luma HF ratio).
  3. Edge & local contrast statistics (Laplacian sharpness, HSV saturation).

Used identically during GenAI detector training and runtime inference to avoid
train/inference skew and provide concrete quantitative evidence in the UI.
"""

from __future__ import annotations

import numpy as np
from PIL import Image


FORENSIC_FEATURE_NAMES = [
    "spectral_ratio",
    "radial_decay_slope",
    "checkerboard_score",
    "high_freq_energy",
    "srm_residual_std",
    "srm_kurtosis",
    "rgb_noise_corr",
    "chroma_hf_ratio",
    "laplacian_var",
    "saturation_mean",
]


def _fit_center_patch(pil_image: Image.Image, target: int = 384) -> Image.Image:
    """
    Preserves aspect ratio while scaling longest/shortest side sensibly, then takes
    a centered square crop of `target`x`target` (avoiding aspect-ratio distortion
    or aggressive shrinking that destroys high-frequency camera/diffusion micro-grain).
    """
    rgb = pil_image.convert("RGB")
    w, h = rgb.size
    min_dim = min(w, h)
    if min_dim < target:
        scale = target / max(1, min_dim)
        rgb = rgb.resize((max(target, int(round(w * scale))), max(target, int(round(h * scale)))), Image.Resampling.BICUBIC)
    elif min_dim > 768:
        # Mild downscale for huge >4K smartphone images while keeping pixel texture crisp
        scale = 768.0 / min_dim
        rgb = rgb.resize((int(round(w * scale)), int(round(h * scale))), Image.Resampling.AREA if hasattr(Image.Resampling, "AREA") else Image.Resampling.LANCZOS)
    w, h = rgb.size
    left = max(0, (w - target) // 2)
    top = max(0, (h - target) // 2)
    return rgb.crop((left, top, left + target, top + target))


def _highpass_residual(arr_2d: np.ndarray) -> np.ndarray:
    """3x3 zero-sum SRM/Laplacian high-pass residual filter normalized by center weight."""
    padded = np.pad(arr_2d, ((1, 1), (1, 1)), mode="reflect")
    center = padded[1:-1, 1:-1]
    neighbors = (
        padded[:-2, :-2] + padded[:-2, 1:-1] + padded[:-2, 2:]
        + padded[1:-1, :-2] + padded[1:-1, 2:]
        + padded[2:, :-2] + padded[2:, 1:-1] + padded[2:, 2:]
    )
    return center - (neighbors / 8.0)


def extract_texture_crop_pil(pil_image: Image.Image, target: int = 256) -> Image.Image:
    """Public helper returning an aspect-preserved high-res center crop for texture/GenAI inspection."""
    return _fit_center_patch(pil_image, target=target)


def extract_visual_forensic_metrics(pil_image: Image.Image) -> dict:
    """
    Extracts full frequency + sensor-physics telemetry dictionary and ordered feature vector.
    """
    patch = _fit_center_patch(pil_image, target=256)
    rgb = np.asarray(patch, dtype=np.float32) / 255.0

    # 1. Luminance & Chrominance residuals (Y, Cb, Cr style differences)
    y_chan = 0.299 * rgb[:, :, 0] + 0.587 * rgb[:, :, 1] + 0.114 * rgb[:, :, 2]
    cb_chan = rgb[:, :, 2] - y_chan
    cr_chan = rgb[:, :, 0] - y_chan

    res_y = _highpass_residual(y_chan)
    res_r = _highpass_residual(rgb[:, :, 0])
    res_g = _highpass_residual(rgb[:, :, 1])
    res_b = _highpass_residual(rgb[:, :, 2])
    res_cb = _highpass_residual(cb_chan)
    res_cr = _highpass_residual(cr_chan)

    srm_std = float(np.std(res_y))
    centered = res_y - float(np.mean(res_y))
    var_y = float(np.mean(centered ** 2)) + 1e-8
    srm_kurtosis = float(np.clip(np.mean(centered ** 4) / (var_y ** 2) - 3.0, -3.0, 50.0))

    # Cross-channel noise correlation (natural Bayer sensors correlate high-freq channel noise differently from diffusion VAEs)
    def _corr(a: np.ndarray, b: np.ndarray) -> float:
        af = a.ravel() - float(np.mean(a))
        bf = b.ravel() - float(np.mean(b))
        denom = float(np.sqrt(np.sum(af * af) * np.sum(bf * bf))) + 1e-8
        return float(np.sum(af * bf) / denom)

    rgb_corr = float((_corr(res_r, res_g) + _corr(res_g, res_b) + _corr(res_r, res_b)) / 3.0)
    chroma_std = float(0.5 * (np.std(res_cb) + np.std(res_cr)))
    chroma_hf_ratio = float(np.clip(chroma_std / (srm_std + 1e-6), 0.0, 3.0))

    # Classical Laplacian variance sharpness + Saturation
    lap = (
        -4.0 * y_chan[1:-1, 1:-1]
        + y_chan[:-2, 1:-1] + y_chan[2:, 1:-1] + y_chan[1:-1, :-2] + y_chan[1:-1, 2:]
    )
    laplacian_var = float(np.log1p(np.var(lap) * 1000.0))
    hsv = np.asarray(patch.convert("HSV"), dtype=np.float32) / 255.0
    saturation_mean = float(np.mean(hsv[:, :, 1]))

    # 2. 2D Fast Fourier Transform with 2D Hann window to prevent border wrap-around artifacts
    win_y = np.hanning(y_chan.shape[0]).astype(np.float32)
    win_x = np.hanning(y_chan.shape[1]).astype(np.float32)
    hann_2d = np.outer(win_y, win_x)
    y_windowed = (y_chan - float(np.mean(y_chan))) * 255.0 * hann_2d

    f = np.fft.fft2(y_windowed)
    fshift = np.fft.fftshift(f)
    mag = np.abs(fshift)
    mag_db = 20.0 * np.log(mag + 1e-8)

    h, w = mag_db.shape
    cy, cx = h // 2, w // 2
    yy, xx = np.ogrid[:h, :w]
    rad = np.hypot(xx - cx, yy - cy)
    rad_int = rad.astype(np.int32)

    high_mask = (rad_int >= 76) & (rad_int <= 128)
    low_mask = (rad_int >= 3) & (rad_int < 38)
    high_freq_energy = float(np.mean(mag_db[high_mask]))
    low_freq_energy = float(np.mean(mag_db[low_mask]))
    spectral_ratio = float(high_freq_energy / (low_freq_energy + 1e-6))

    # Radial azimuthal log-log slope (log power vs log frequency r in [8..115])
    max_r = 120
    radial_means = np.bincount(rad_int.ravel(), weights=mag_db.ravel())
    radial_counts = np.bincount(rad_int.ravel())
    valid_r = np.arange(8, min(max_r, len(radial_counts)))
    counts_slice = np.maximum(1, radial_counts[valid_r])
    prof = radial_means[valid_r] / counts_slice
    log_r = np.log10(valid_r.astype(np.float32))
    slope = float(np.polyfit(log_r, prof, 1)[0]) if len(valid_r) > 4 else -10.0

    # Genuine periodic checkerboard excess at high-frequency half/quarter-Nyquist harmonics
    # Comparing local 3x3 peak average against surrounding 9x9 background annulus suppresses speckle noise
    checker_pts = [
        (cy // 2, cx // 2),
        (cy // 2, 3 * cx // 2),
        (3 * cy // 2, cx // 2),
        (3 * cy // 2, 3 * cx // 2),
    ]
    z_peaks = []
    spec_std = float(np.std(mag_db[rad_int >= 12])) + 1e-6
    for py, px in checker_pts:
        inner = mag_db[max(0, py - 1) : min(h, py + 2), max(0, px - 1) : min(w, px + 2)]
        outer = mag_db[max(0, py - 6) : min(h, py + 7), max(0, px - 6) : min(w, px + 7)]
        if inner.size > 0 and outer.size > inner.size:
            excess = max(0.0, float(np.mean(inner)) - float(np.median(outer)))
            z_peaks.append(excess / spec_std)
    mean_z = float(np.mean(z_peaks)) if z_peaks else 0.0
    checkerboard_score = float(np.clip(mean_z / 2.5, 0.0, 1.0))

    has_anomaly = bool(
        checkerboard_score > 0.45
        or spectral_ratio > 0.72
        or (slope > -58.0 and spectral_ratio > 0.68)
    )

    vector = np.array([
        spectral_ratio,
        slope,
        checkerboard_score,
        high_freq_energy,
        srm_std,
        srm_kurtosis,
        rgb_corr,
        chroma_hf_ratio,
        laplacian_var,
        saturation_mean,
    ], dtype=np.float32)

    return {
        "spectral_ratio": round(spectral_ratio, 4),
        "radial_decay_slope": round(slope, 3),
        "checkerboard_score": round(checkerboard_score, 4),
        "high_freq_energy": round(high_freq_energy, 2),
        "srm_residual_std": round(srm_std, 5),
        "srm_kurtosis": round(srm_kurtosis, 3),
        "rgb_noise_corr": round(rgb_corr, 4),
        "chroma_hf_ratio": round(chroma_hf_ratio, 4),
        "laplacian_var": round(laplacian_var, 4),
        "saturation_mean": round(saturation_mean, 4),
        "has_genai_frequency_anomaly": has_anomaly,
        "feature_vector": vector,
    }
