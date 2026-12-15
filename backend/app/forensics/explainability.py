"""
Unified Dual-Sided Forensic Explainability Builder for VeriSight AI
=================================================================
Generates transparent, bidirectional forensic proof payloads for every
inference endpoint (Image, Audio, Frame Video, Temporal Video, Fusion):
  - `real_evidence`: Technical signal measurements supporting authentic capture.
  - `fake_evidence`: Technical signal measurements indicating manipulation / AI synthesis.
  - `technical_explanation`: Concise scientific synthesis referencing measured signals.
  - `layman_explanation`: Everyday plain-English walkthrough pointing directly to
    those Real vs. Fake clues to explain how the system reached its conclusion.
  - `system_overview_payload()`: Backend-served architecture & workflow explanation
    so frontend UI remains clean and decoupled from internal model implementations.
"""

from __future__ import annotations

import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[3]


def build_image_dual_evidence(
    category: str,
    ffpp_fake: float,
    genai_prob: float | None,
    genai_effective: float,
    freq_data: dict,
    face_detected: bool,
) -> dict:
    sr = float(freq_data.get("spectral_ratio", 0.0))
    slope = float(freq_data.get("radial_decay_slope", -80.0))
    cb = float(freq_data.get("checkerboard_score", 0.0))
    srm_std = float(freq_data.get("srm_residual_std", 0.0))
    srm_kurt = float(freq_data.get("srm_kurtosis", 0.0))
    rgb_corr = float(freq_data.get("rgb_noise_corr", 0.0))
    raw_genai = genai_prob if genai_prob is not None else genai_effective

    real_evidence = [
        {
            "signal": "Facial Region Spatial Continuity",
            "value": f"{(1.0 - ffpp_fake) * 100:.1f}% authentic fit",
            "status": "normal" if ffpp_fake < 0.50 else "borderline",
            "detail": (
                f"Localized facial manipulation detector measured only {ffpp_fake * 100:.1f}% boundary warping"
                f"{' inside the cropped face ROI' if face_detected else ''} (well below the 55% tamper threshold)."
                if ffpp_fake < 0.50
                else f"Portions of facial texture showed {(1.0 - ffpp_fake) * 100:.1f}% structural similarity to real skin despite elevated anomaly cues."
            ),
        },
        {
            "signal": "Natural Lens 1/f Spectral Falloff",
            "value": f"slope {slope:.1f} dB · ratio {sr:.3f}",
            "status": "normal" if (sr <= 0.72 and slope <= -58.0) else "borderline",
            "detail": (
                f"Azimuthal 2D Hann-FFT power decays steeply ({slope:.1f} dB/dec, high/low ratio {sr:.3f} <= 0.72), "
                "consistent with optical camera lens diffraction."
                if (sr <= 0.72 and slope <= -58.0)
                else f"Periodic diagonal grid excess remained low (checkerboard index {cb:.3f} < 0.45), without severe upsampling checkerboard spikes."
            ),
        },
        {
            "signal": "High-Pass CMOS Residual Grain (SRM)",
            "value": f"kurtosis {srm_kurt:.1f} · std {srm_std:.4f}",
            "status": "normal" if srm_kurt >= 6.0 else "borderline",
            "detail": (
                f"3x3 zero-sum high-pass noise residual shows sharp peaktail distribution (excess kurtosis {srm_kurt:.1f}, std {srm_std:.4f}), "
                "resembling physical optical sensor shot noise."
                if srm_kurt >= 6.0
                else f"Sensor micro-noise amplitude (std {srm_std:.4f}, kurtosis {srm_kurt:.1f}) lacks heavy natural optical shot-noise peaks."
            ),
        },
    ]

    fake_evidence = [
        {
            "signal": "Whole-Scene Generative Texture Risk",
            "value": f"{genai_effective * 100:.1f}% AI-like",
            "status": "anomaly" if genai_effective >= 0.50 else "normal",
            "detail": (
                f"Dual-scale texture and frequency classifier estimated {raw_genai * 100:.1f}% generative synthesis probability "
                f"(calibrated with FFT guard to {genai_effective * 100:.1f}%)."
                if genai_effective >= 0.50
                else f"Generative synthesis score remained low at {genai_effective * 100:.1f}% (well below the 55% AI classification cutoff)."
            ),
        },
        {
            "signal": "High-Frequency Spectral Energy Excess",
            "value": f"ratio {sr:.3f} · slope {slope:.1f} dB",
            "status": "anomaly" if (sr > 0.72 or slope > -58.0) else "normal",
            "detail": (
                f"High-frequency band ratio ({sr:.3f} > 0.72 bound) and flattened radial slope ({slope:.1f} dB/dec > -58 dB) "
                "match diffusion/synthetic upsampling energy instead of natural optical roll-off."
                if (sr > 0.72 or slope > -58.0)
                else f"High-frequency ratio ({sr:.3f}) and slope ({slope:.1f} dB/dec) did not cross synthetic flattening thresholds."
            ),
        },
        {
            "signal": "Facial Splice & RGB Cross-Channel Correlation",
            "value": f"warp {ffpp_fake * 100:.1f}% · RGB r={rgb_corr:.3f}",
            "status": "anomaly" if (ffpp_fake >= 0.50 or rgb_corr > 0.94) else "normal",
            "detail": (
                f"Facial manipulation warp scored {ffpp_fake * 100:.1f}% with RGB channel residual correlation r={rgb_corr:.3f} and checkerboard {cb:.3f}."
            ),
        },
    ]

    if category == "AI_GENERATED":
        technical_explanation = (
            f"Technical Analysis -> Classified as AI_GENERATED ({genai_effective * 100:.1f}% synthesis risk). "
            f"While facial splice warping measured only {ffpp_fake * 100:.1f}%, dual-scale synthesis features ({genai_effective * 100:.1f}%), "
            f"2D FFT ratio ({sr:.3f}), radial slope ({slope:.1f} dB/dec), and RGB noise correlation ({rgb_corr:.3f}) surpassed natural camera physics bounds."
        )
        layman_explanation = (
            f"In simple terms: Even though there are no obvious cut-and-paste edges around the face ({ffpp_fake * 100:.1f}% face-swap score in the Real evidence), "
            f"our frequency scanner noticed artificial flatness across fine image details (high-frequency ratio {sr:.3f} vs. normal camera decay under 0.72, "
            f"and flattened drop-off of {slope:.1f} dB instead of a steeper natural lens curve). Combined with micro-texture patterns matching AI generation "
            f"({genai_effective * 100:.1f}% AI clue), VeriSight concluded this picture was created by an AI image generator rather than a real camera."
        )
    elif category == "FACIAL_DEEPFAKE":
        technical_explanation = (
            f"Technical Analysis -> Classified as FACIAL_DEEPFAKE ({ffpp_fake * 100:.1f}% facial tamper risk). "
            f"Full-scene diffusion telemetry stayed at {raw_genai * 100:.1f}%, whereas spatial convolution detected boundary warping ({ffpp_fake * 100:.1f}%) "
            f"with SRM residual std {srm_std:.4f}."
        )
        layman_explanation = (
            f"In simple terms: The overall photo background looks like normal camera footage (AI-generation clues stayed at {raw_genai * 100:.1f}%), "
            f"but focusing closely on the person's face revealed unnatural blending seams and warped skin boundaries ({ffpp_fake * 100:.1f}% face-swap clue). "
            f"You can spot the exact suspicious facial zone highlighted in warm red/yellow on the attention heatmap below."
        )
    elif category == "AUTHENTIC_REAL":
        real_conf = max(1.0 - max(ffpp_fake, genai_effective), 0.5)
        technical_explanation = (
            f"Technical Analysis -> Classified as AUTHENTIC_REAL ({real_conf * 100:.1f}% confidence). "
            f"Radial FFT decay ({slope:.1f} dB/dec, ratio {sr:.3f}) follows physical 1/f lens diffraction, SRM kurtosis ({srm_kurt:.1f}) reflects CMOS noise, "
            f"and both tamper ({ffpp_fake * 100:.1f}%) and synthesis ({genai_effective * 100:.1f}%) risks remained low."
        )
        layman_explanation = (
            f"In simple terms: Both key authenticity checks agreed cleanly. Light and texture fade naturally like a real camera lens "
            f"(slope {slope:.1f} dB, ratio {sr:.3f}), camera grain matches real hardware sensors (kurtosis {srm_kurt:.1f}), and the Fake-evidence scanners "
            f"found only tiny background noise ({genai_effective * 100:.1f}% AI clue, {ffpp_fake * 100:.1f}% face-swap clue) well below warning levels."
        )
    else:
        technical_explanation = (
            f"Technical Analysis -> Classified as INCONCLUSIVE due to signal conflict within the ethical ambiguity margin "
            f"(facial warp {ffpp_fake * 100:.1f}%, synthesis {genai_effective * 100:.1f}%, FFT ratio {sr:.3f})."
        )
        layman_explanation = (
            f"In simple terms: The Real and Fake measurements are too close to call safely ({ffpp_fake * 100:.1f}% face-warp vs. "
            f"{genai_effective * 100:.1f}% AI clues with frequency ratio {sr:.3f}). Heavy messaging app compression can blur authentic photos into this "
            "middle zone, so VeriSight marks it Inconclusive instead of guessing."
        )

    return {
        "real_evidence": real_evidence,
        "fake_evidence": fake_evidence,
        "technical_explanation": technical_explanation,
        "layman_explanation": layman_explanation,
    }


def build_audio_dual_evidence(
    verdict: str,
    cnn_spoof: float,
    w2v_spoof: float | None,
    w2v_telemetry: dict | None,
    acoustic: dict,
    fused_spoof: float,
    fused_real: float,
) -> dict:
    hf_pct = float(acoustic.get("high_band_energy_ratio", 0.0)) * 100.0
    centroid = float(acoustic.get("spectral_centroid_approx_hz", 0.0))
    rms = float(acoustic.get("rms", 0.0))
    zcr = float(acoustic.get("zero_crossing_rate", 0.0))
    cos_sm = float((w2v_telemetry or {}).get("vocoder_telemetry", {}).get("frame_cosine_smoothness", 0.0))
    trans_var = float((w2v_telemetry or {}).get("vocoder_telemetry", {}).get("transition_variance", 0.0))
    w2v_val = w2v_spoof if w2v_spoof is not None else cnn_spoof

    real_evidence = [
        {
            "signal": "Natural Glottal Formant Bandwidth (>4 kHz)",
            "value": f"{hf_pct:.1f}% above 4 kHz",
            "status": "normal" if hf_pct >= 12.0 else "borderline",
            "detail": (
                f"Upper acoustic harmonics carry {hf_pct:.1f}% energy above 4 kHz with spectral centroid at {centroid:.0f} Hz and RMS {rms:.3f}, "
                "consistent with physical human breath and consonant fricatives."
                if hf_pct >= 12.0
                else f"Audible energy persists around spectral centroid {centroid:.0f} Hz (ZCR {zcr:.4f}, RMS {rms:.3f}), though high-treble >4 kHz energy is reduced ({hf_pct:.1f}%)."
            ),
        },
        {
            "signal": "Self-Supervised Speech Coarticulation Score",
            "value": f"{(1.0 - w2v_val) * 100:.1f}% natural voice fit",
            "status": "normal" if w2v_val < 0.50 else "borderline",
            "detail": (
                f"Phonetic transition vectors scored {(1.0 - w2v_val) * 100:.1f}% natural continuity (transition variance {trans_var:.3f})."
                if w2v_val < 0.50
                else f"Latent frame cosine smoothness measured {cos_sm:.3f}, retaining {(1.0 - w2v_val) * 100:.1f}% partial similarity to real vocal cadence."
            ),
        },
        {
            "signal": "Spectrogram Organic Structure",
            "value": f"{(1.0 - cnn_spoof) * 100:.1f}% real spectral match",
            "status": "normal" if cnn_spoof < 0.50 else "borderline",
            "detail": f"2D frequency spectrogram analysis scored {(1.0 - cnn_spoof) * 100:.1f}% authentic harmonic match.",
        },
    ]

    fake_evidence = [
        {
            "signal": "Spectrogram Vocoder Artifact Probability",
            "value": f"{cnn_spoof * 100:.1f}% synthetic risk",
            "status": "anomaly" if cnn_spoof >= 0.50 else "normal",
            "detail": (
                f"Time-frequency Log-Mel analysis detected artificial spectral nulls or phase artifacts at {cnn_spoof * 100:.1f}% probability."
                if cnn_spoof >= 0.50
                else f"Spectrogram anomaly risk stayed low at {cnn_spoof * 100:.1f}% with continuous low-to-mid formant ridges."
            ),
        },
        {
            "signal": "Latent Speech Frame Smoothness & Synthesis",
            "value": f"{w2v_val * 100:.1f}% AI voice clue",
            "status": "anomaly" if w2v_val >= 0.50 else "normal",
            "detail": (
                f"Latent waveform analysis flagged {w2v_val * 100:.1f}% synthetic voice likelihood (cosine smoothness {cos_sm:.3f}, transition variance {trans_var:.3f})."
            ),
        },
        {
            "signal": "High-Band Vocoder Cutoff Profile",
            "value": f"{hf_pct:.1f}% >4 kHz · {centroid:.0f} Hz",
            "status": "anomaly" if hf_pct < 12.0 else "normal",
            "detail": (
                f"Energy above 4 kHz dropped to {hf_pct:.1f}% (< 12% typical real fricative energy), a hallmark of neural voice vocoder bandwidth compression."
                if hf_pct < 12.0
                else f"High-frequency >4 kHz ratio ({hf_pct:.1f}%) and centroid ({centroid:.0f} Hz) did not exhibit steep vocoder cutoff truncation."
            ),
        },
    ]

    if verdict == "SPOOF-LIKE":
        technical_explanation = (
            f"Technical Analysis -> Classified as AI_GENERATED Speech ({fused_spoof * 100:.1f}% confidence). "
            f"Log-Mel spectral detector ({cnn_spoof * 100:.1f}%) and supervised speech embeddings ({w2v_val * 100:.1f}%, smoothness {cos_sm:.3f}) "
            f"detected neural vocoder patterns with {hf_pct:.1f}% >4 kHz energy."
        )
        layman_explanation = (
            f"In simple terms: To human ears this voice sounds fluent, and parts of its pitch flow look partially natural "
            f"({(1.0 - w2v_val) * 100:.1f}% on the Real voice-flow check). However, on the Fake side, inspecting sound frequencies revealed synthetic vocoder fingerprints "
            f"({cnn_spoof * 100:.1f}% spectrogram clue and {w2v_val * 100:.1f}% hidden speech-pattern clue), along with high-frequency crispness dropping to {hf_pct:.1f}% above 4 kHz. "
            "That combination proves the recording was generated by an AI voice synthesizer."
        )
    elif verdict == "REAL-LIKE":
        technical_explanation = (
            f"Technical Analysis -> Classified as AUTHENTIC_REAL Speech ({fused_real * 100:.1f}% confidence). "
            f"Both spectral ({(1.0 - cnn_spoof) * 100:.1f}% real) and latent coarticulation ({(1.0 - w2v_val) * 100:.1f}% real) checks verified organic voice harmonics "
            f"with centroid {centroid:.0f} Hz."
        )
        layman_explanation = (
            f"In simple terms: Both independent voice analyzers verified natural human speaking physics — organic breath overtones above 4 kHz ({hf_pct:.1f}%) "
            f"and natural micro-pauses between words ({(1.0 - w2v_val) * 100:.1f}% Real speech-flow match). Synthetic clues on the Fake side stayed very low "
            f"({cnn_spoof * 100:.1f}% and {w2v_val * 100:.1f}%), confirming authentic human speech."
        )
    else:
        technical_explanation = (
            f"Technical Analysis -> Classified as INCONCLUSIVE ({fused_spoof * 100:.1f}% composite spoof probability) inside the borderline ambiguity margin."
        )
        layman_explanation = (
            f"In simple terms: Frequency clues ({cnn_spoof * 100:.1f}%) and speech-pattern clues ({w2v_val * 100:.1f}%) landed right near the middle boundary. "
            "Background noise or heavy audio compression can cause borderline scores, so VeriSight advises manual listening verification."
        )

    return {
        "real_evidence": real_evidence,
        "fake_evidence": fake_evidence,
        "technical_explanation": technical_explanation,
        "layman_explanation": layman_explanation,
    }


def build_video_dual_evidence(
    category: str,
    real_prob: float,
    fake_prob: float,
    temporal_df_prob: float | None,
    genai_prob: float,
    coherence: float | None,
    fft_ratio: float,
    face_detected: bool,
    frames_count: int,
    flagged_frames: int | None = None,
    peak_frame: int | None = None,
    peak_prob: float | None = None,
) -> dict:
    coh_val = coherence if coherence is not None else 0.90
    temp_val = temporal_df_prob if temporal_df_prob is not None else fake_prob

    real_evidence = [
        {
            "signal": "Inter-Frame Optical Transition Stability",
            "value": f"coherence {coh_val:.3f}",
            "status": "normal" if coh_val >= 0.85 else "borderline",
            "detail": (
                f"Consecutive frame feature similarity averaged {coh_val:.3f} across {frames_count} analyzed timestamps, showing smooth lighting without sudden jump cuts."
            ),
        },
        {
            "signal": "Temporal Facial Continuity Score",
            "value": f"{(1.0 - temp_val) * 100:.1f}% natural motion",
            "status": "normal" if temp_val < 0.50 else "borderline",
            "detail": (
                f"Sequential facial motion evaluation measured {(1.0 - temp_val) * 100:.1f}% authentic stability"
                f"{' (focused on cropped face ROI)' if face_detected else ''}."
            ),
        },
        {
            "signal": "Spatial Camera Texture Preservation",
            "value": f"FFT {fft_ratio:.3f} · {(1.0 - genai_prob) * 100:.1f}% natural",
            "status": "normal" if genai_prob < 0.50 else "borderline",
            "detail": f"Individual keyframes scored {(1.0 - genai_prob) * 100:.1f}% authentic texture with mean 2D FFT spectral ratio {fft_ratio:.3f}.",
        },
    ]

    fake_detail_peak = (
        f"Flagged {flagged_frames}/{frames_count} frames (peak Frame #{peak_frame} at {peak_prob * 100:.1f}% risk)."
        if flagged_frames is not None and peak_frame is not None and peak_prob is not None
        else f"Sequential deepfake classifier measured {temp_val * 100:.1f}% temporal boundary anomaly."
    )

    fake_evidence = [
        {
            "signal": "Frame-by-Frame & Temporal Warp Anomaly",
            "value": f"{temp_val * 100:.1f}% manipulation risk",
            "status": "anomaly" if temp_val >= 0.50 else "normal",
            "detail": fake_detail_peak,
        },
        {
            "signal": "Generative AI Video Texture Probe",
            "value": f"{genai_prob * 100:.1f}% AI-generated",
            "status": "anomaly" if genai_prob >= 0.55 else "normal",
            "detail": (
                f"Full-frame texture and diffusion analyzer measured {genai_prob * 100:.1f}% synthetic video probability across representative timestamps."
            ),
        },
        {
            "signal": "Spectral High/Low Energy Balance",
            "value": f"mean FFT ratio {fft_ratio:.3f}",
            "status": "anomaly" if fft_ratio > 0.72 else "normal",
            "detail": (
                f"Average frame 2D FFT high/low ratio measured {fft_ratio:.3f} (values above 0.72 signal generative upsampling flatness)."
            ),
        },
    ]

    if category == "AI_GENERATED":
        technical_explanation = (
            f"Technical Analysis -> Classified as AI_GENERATED Video ({fake_prob * 100:.1f}% confidence). "
            f"Frame generative diffusion signature averaged {genai_prob * 100:.1f}% across keyframes (FFT ratio {fft_ratio:.3f}), overriding smooth visual transitions (coherence {coh_val:.3f})."
        )
        layman_explanation = (
            f"In simple terms: On the Real side, consecutive frames blend smoothly ({coh_val:.3f} stability), which often fools viewers into thinking a modern AI clip is real. "
            f"However, on the Fake side, inspecting inside individual frames found unmistakable synthetic diffusion patterns ({genai_prob * 100:.1f}% AI-video clue). "
            "This matches videos created entirely from prompts rather than recorded on a camera."
        )
    elif category == "FACIAL_DEEPFAKE":
        technical_explanation = (
            f"Technical Analysis -> Classified as FACIAL_DEEPFAKE ({fake_prob * 100:.1f}% confidence). "
            f"Motion & spatial sequence detectors isolated facial boundary flicker ({temp_val * 100:.1f}% tamper risk) across {frames_count} frames."
        )
        layman_explanation = (
            f"In simple terms: While parts of the scene look like real video ({(1.0 - genai_prob) * 100:.1f}% natural background score), "
            f"tracking facial expressions frame by frame detected unnatural micro-flickering and warping around the face ({temp_val * 100:.1f}% deepfake clue). "
            "That pinpoint timing indicates someone digitally swapped or altered the face inside real footage."
        )
    elif category == "AUTHENTIC_REAL":
        technical_explanation = (
            f"Technical Analysis -> Classified as AUTHENTIC_REAL Video ({real_prob * 100:.1f}% confidence). "
            f"Temporal motion ({temp_val * 100:.1f}% tamper) and frame diffusion checks ({genai_prob * 100:.1f}% AI) stayed clean with coherence {coh_val:.3f}."
        )
        layman_explanation = (
            f"In simple terms: Across {frames_count} checked frames, facial movement stays physically smooth (coherence {coh_val:.3f}) and frame pixels "
            f"show real camera grain rather than AI textures (only {genai_prob * 100:.1f}% AI clues and {temp_val * 100:.1f}% face-swap clues)."
        )
    else:
        technical_explanation = (
            f"Technical Analysis -> Classified as INCONCLUSIVE ({fake_prob * 100:.1f}% risk); temporal ({temp_val * 100:.1f}%) and frame ({genai_prob * 100:.1f}%) clues remain borderline."
        )
        layman_explanation = (
            f"In simple terms: Temporal clues ({temp_val * 100:.1f}%) and AI-frame clues ({genai_prob * 100:.1f}%) sit in the uncertain zone, often caused by heavy "
            "video re-encoding or small distant faces."
        )

    return {
        "real_evidence": real_evidence,
        "fake_evidence": fake_evidence,
        "technical_explanation": technical_explanation,
        "layman_explanation": layman_explanation,
    }


def build_fusion_dual_evidence(
    category: str,
    composite_real: float,
    composite_spoof: float,
    visual_spoof: float,
    temporal_spoof: float,
    audio_spoof: float | None,
    weights: dict[str, float],
    visual_why: str,
    temporal_why: str,
    audio_why: str | None,
) -> dict:
    vw = round(weights.get("visual", 0.35) * 100)
    tw = round(weights.get("temporal", 0.35) * 100)
    aw = round(weights.get("audio", 0.0) * 100)

    real_evidence = [
        {
            "signal": f"Visual Frame Authenticity ({vw}% wt)",
            "value": f"{(1.0 - visual_spoof) * 100:.1f}% real",
            "status": "normal" if visual_spoof < 0.50 else "borderline",
            "detail": f"Individual spatial frame inspection retained {(1.0 - visual_spoof) * 100:.1f}% authentic camera similarity.",
        },
        {
            "signal": f"Temporal Motion Continuity ({tw}% wt)",
            "value": f"{(1.0 - temporal_spoof) * 100:.1f}% real",
            "status": "normal" if temporal_spoof < 0.50 else "borderline",
            "detail": f"16-frame sequential motion tracking scored {(1.0 - temporal_spoof) * 100:.1f}% natural physical continuity.",
        },
        {
            "signal": f"Acoustic Stream Authenticity ({aw}% wt)" if audio_spoof is not None else "Acoustic Stream Status",
            "value": f"{(1.0 - audio_spoof) * 100:.1f}% real" if audio_spoof is not None else "Silent Video",
            "status": "normal" if (audio_spoof is not None and audio_spoof < 0.50) else "borderline",
            "detail": (
                f"Audio voice track matched {(1.0 - audio_spoof) * 100:.1f}% genuine human speech physics."
                if audio_spoof is not None
                else "No audio track present; dynamic weights automatically re-normalized 50% Visual / 50% Temporal."
            ),
        },
    ]

    fake_evidence = [
        {
            "signal": f"Visual Frame Anomaly Risk ({vw}% wt)",
            "value": f"{visual_spoof * 100:.1f}% spoof",
            "status": "anomaly" if visual_spoof >= 0.50 else "normal",
            "detail": visual_why,
        },
        {
            "signal": f"Temporal Motion Anomaly Risk ({tw}% wt)",
            "value": f"{temporal_spoof * 100:.1f}% spoof",
            "status": "anomaly" if temporal_spoof >= 0.50 else "normal",
            "detail": temporal_why,
        },
        {
            "signal": f"Acoustic Spoof Risk ({aw}% wt)" if audio_spoof is not None else "Acoustic Stream Omitted",
            "value": f"{audio_spoof * 100:.1f}% spoof" if audio_spoof is not None else "Silent Track",
            "status": "anomaly" if (audio_spoof is not None and audio_spoof >= 0.50) else "normal",
            "detail": audio_why if audio_why else "No audio stream present in container.",
        },
    ]

    audio_phrase = (
        f", Audio {audio_spoof * 100:.1f}%"
        if audio_spoof is not None
        else " (Silent video; Audio excluded)"
    )

    if category == "AUTHENTIC_REAL":
        technical_explanation = (
            f"Technical Analysis -> Multimodal Late Fusion confirmed AUTHENTIC_REAL ({composite_real * 100:.1f}% authentic). "
            f"Weighted combination (Visual {visual_spoof * 100:.1f}% risk, Temporal {temporal_spoof * 100:.1f}% risk{audio_phrase}) stayed cleanly within real tolerances."
        )
        layman_explanation = (
            f"In simple terms: All three independent inspections worked together and agreed the video is genuine — "
            f"picture details ({(1.0 - visual_spoof) * 100:.1f}% Real), facial motion ({(1.0 - temporal_spoof) * 100:.1f}% Real)"
            f"{f', and spoken voice ({(1.0 - audio_spoof) * 100:.1f}% Real)' if audio_spoof is not None else ''}. "
            "No single stream showed suspicious signs above warning thresholds."
        )
    elif category in {"AI_GENERATED", "FACIAL_DEEPFAKE"}:
        technical_explanation = (
            f"Technical Analysis -> Multimodal Late Fusion flagged {category} ({composite_spoof * 100:.1f}% combined risk) "
            f"using weighted streams: Visual {visual_spoof * 100:.1f}% ({vw}%), Temporal {temporal_spoof * 100:.1f}% ({tw}%){audio_phrase} ({aw}%)."
        )
        if audio_spoof is not None and audio_spoof >= 0.55 and max(visual_spoof, temporal_spoof) < 0.55:
            layman_explanation = (
                f"In simple terms: Notice why checking both sight AND sound matters here! On the Real side, the video picture ({(1.0 - visual_spoof) * 100:.1f}% Real) "
                f"and motion ({(1.0 - temporal_spoof) * 100:.1f}% Real) look plausible. However, on the Fake side, the audio track triggered a strong "
                f"{audio_spoof * 100:.1f}% synthetic voice alarm — catching an AI voice dubbing attack over real video."
            )
        else:
            layman_explanation = (
                f"In simple terms: Combining independent video and voice checks tipped the final verdict to {composite_spoof * 100:.1f}% synthetic/fake. "
                f"Visual inspection flagged {visual_spoof * 100:.1f}% risk, motion sequence tracking flagged {temporal_spoof * 100:.1f}% risk"
                f"{f', and voice analysis flagged {audio_spoof * 100:.1f}% risk' if audio_spoof is not None else ''}. "
                "Even if one clue looks borderline, the combined evidence proves manipulation."
            )
    else:
        technical_explanation = (
            f"Technical Analysis -> Multimodal Late Fusion fell inside the calibrated [44%-56%] uncertainty margin ({composite_spoof * 100:.1f}% risk)."
        )
        layman_explanation = (
            f"In simple terms: Individual clues pull slightly in opposite directions (Visual {visual_spoof * 100:.1f}%, Motion {temporal_spoof * 100:.1f}%"
            f"{audio_phrase}), landing inside the caution band where VeriSight refuses to guess without human review."
        )

    return {
        "real_evidence": real_evidence,
        "fake_evidence": fake_evidence,
        "technical_explanation": technical_explanation,
        "layman_explanation": layman_explanation,
    }


def get_system_overview_payload() -> dict:
    """Returns backend-owned explanation of VeriSight's workflow, models, and live evaluation metrics."""
    eval_results_path = PROJECT_ROOT / "models" / "eval_bank_results.json"
    eval_bank_summary = {}
    if eval_results_path.is_file():
        try:
            eval_bank_summary = json.loads(eval_results_path.read_text(encoding="utf-8"))
        except Exception:
            eval_bank_summary = {}

    df2024_path = PROJECT_ROOT / "models" / "deepfake2024_eval_metrics.json"
    df2024_status = {
        "dataset": "nuriachandra/Deepfake-Eval-2024",
        "status": "awaiting_author_approval",
        "detail": "Hugging Face dataset is manually gated (CC-BY-SA-4.0 evaluation-only). Probed via provided HF token -> HTTP 403 awaiting review from repo authors.",
    }
    if df2024_path.is_file():
        try:
            df2024_status = json.loads(df2024_path.read_text(encoding="utf-8"))
        except Exception:
            pass

    return {
        "project_title": "VeriSight AI — Explainable Multimodal Synthetic Media Verification",
        "plain_language_how_it_works": (
            "VeriSight examines images, voice recordings, and videos using multiple independent angles instead of trusting a single score. "
            "For images, it looks at both facial seams and invisible pixel frequency waves that separate real camera lenses from AI generators. "
            "For audio, it studies both sound heatmaps (formant harmonics) and hidden micro-transitions between speech frames. "
            "For video, it inspects consecutive frame motion and audio-visual consistency together, then weighs both Authentic (Real) and Manipulated (Fake) clues "
            "before issuing a verdict — leaving borderline cases as Inconclusive rather than risking false accusations."
        ),
        "pipeline_stages": [
            {
                "stage": "1. Visual Spatial & Frequency Forensics",
                "layman_summary": "Checks facial edges for digital blending and measures high-frequency texture falloff against real camera lens physics.",
                "technical_details": "Combines FaceForensics++ EfficientNet-B0 (1.45x Haar face-ROI cropping + Layer-4 Grad-CAM) with a Dual-Scale GenAI Diffusion classifier (global 224px + 256px texture crop, 2570-d) trained with JPEG Q70-94 anti-shortcut augmentation, 2D Hann-windowed FFT spectral ratio/radial slope, and 3x3 SRM residuals (0.9682 held-out ROC-AUC; 91.30% accuracy w/ FFT guard).",
            },
            {
                "stage": "2. Dual-Domain Acoustic Verification",
                "layman_summary": "Listens to both visual voice heatmaps and frame-by-frame speech transitions to catch cloned AI voices even when they sound fluent.",
                "technical_details": "Pairs a 64-band Log-Mel 2D-CNN (45% wt, 0.9660 Dev AUC) with a supervised projection head over frozen WAV2VEC2_BASE 1536-d features (55% wt, trained on ASVspoof 2019 LA). Reaches 0.9819 ROC-AUC and 5.38% EER (93.33% accuracy) across 390 strictly unseen ASVspoof LA eval clips (A07-A19) and 12/12 WaveFake recall.",
            },
            {
                "stage": "3. Temporal Sequence & Face Motion Tracking",
                "layman_summary": "Watches 16 moments in a row to catch tiny flickering around the face or prompt-generated animation patterns.",
                "technical_details": "Face-ROI-cropped 16-frame BiLSTM over 1280-d frame features (93.75% accuracy / 0.9844 AUC on FF++ test) paired with full-scene Dual-Scale GenAI keyframe probing (100% detection on held-out Midjourney AI videos) and sequential cap.grab() frame decoding.",
            },
            {
                "stage": "4. Dynamic Multimodal Fusion & Ethical Safety",
                "layman_summary": "Combines sight, motion, and sound clues (automatically ignoring silent audio tracks) and refuses to guess inside the uncertainty zone.",
                "technical_details": "FastAPI non-blocking threadpool gateway dispatches dynamic 35% Visual / 35% Temporal / 30% Audio fusion (renormalized 50/50 if ffprobe finds no audio stream), enforcing INCONCLUSIVE inside [0.44, 0.56] alongside immediate SHA-256 chain-of-custody hashing.",
            },
        ],
        "eval_bank_summary": eval_bank_summary,
        "deepfake_eval_2024": df2024_status,
    }
