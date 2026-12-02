# VeriSight AI: Explainable Multimodal Deepfake & Generative AI Detection System

**Comprehensive Architecture, Engineering, Experimental Evaluation & Project Report (v2.2)**

---

## Academic & Project Metadata

| Field | Details |
|---|---|
| **Institution** | Chanakya University, Bengaluru, India — School of Engineering |
| **Program** | Bachelor of Computer Applications (BCA), Batch 2023–2027 |
| **Student Investigator** | Sonali Gupta (`CU23BCA0060A`) |
| **Project Supervisor** | Dr. Bharath Setturu |
| **Repository** | `https://github.com/Sonali-CU/VeriSight-AI` |
| **Tech Stack** | FastAPI 2.2 · PyTorch 2.15 (CPU) · Torchaudio · MediaPipe · React 19.3 · TypeScript · Three.js / React Three Fiber · Vite 8.3 |
| **Verification Status** | `11/11` Pytest Automated Tests Passing · Production Vite Build Verified · Live E2E Browser Audit (0 Console Errors) |

---

## 1. Executive Abstract & Problem Statement

### 1.1 Executive Abstract
**VeriSight AI** is a locally deployable, explainable multimodal digital forensics platform engineered to screen images, speech recordings, and video containers for synthetic manipulation and generative AI synthesis. Combining spatial convolutional inspection (`EfficientNet-B0` with Layer-4 Grad-CAM and 2D Fast Fourier Transform frequency telemetry), temporal video modeling (`16-frame Bidirectional LSTM`), dual-domain speech forensics (`AudioSpoofCNN` trained on ASVspoof 2019 LA paired with `Wav2Vec 2.0 Base` vocoder smoothness analysis), calibrated dynamic late fusion, and immediate SHA-256 cryptographic hashing, the entire stack operates offline on standard CPU laptops behind a React 19 + Three.js cybersecurity interface.

### 1.2 Problem Statement
Rapid improvements in synthetic media generation have created a **dual-paradigm media authenticity threat** across cybersecurity, identity verification (e-KYC), journalism, and legal evidence handling:

1. **Facial Swaps & Temporal Boundary Warping:** Autoencoder/FaceSwap pipelines blend manipulated faces onto target subjects, introducing subtle inter-frame flicker and edge seams easily overlooked under standard video playback and compression.
2. **Post-2023 Generative Synthesis (Diffusion & Neural Vocoders):** Latent diffusion models and neural TTS voice clones synthesize pixels and waveforms directly from noise without facial cut-and-paste boundaries, shifting spoofing signatures into high-frequency spectral domains and vocoder phase transitions.
3. **Asymmetric Multimodal Attacks:** Unimodal classifiers fail on cross-modal forgeries—for example, authentic video dubbed with cloned AI speech passes visual-only checks completely undetected.
4. **Black-Box Opacity & Custody Gaps:** Proprietary cloud APIs lack local privacy guarantees, rarely expose pixel/spectral explainability, provide binary verdicts without uncertainty margins, and omit bitstream chain-of-custody hashing.

### 1.3 Core Engineering Objectives
- Enforce **source-disjoint data splitting** so training, validation, and test sets share zero speaker or subject identities.
- Build **CPU-compatible multimodal inference pipelines** pairing spatial, temporal, and acoustic detectors.
- Expose human-interpretable **Explainable AI (XAI)** visualizations (Grad-CAM, 2D/3D Log-Mel spectrograms, per-frame risk cards, and plain-English decoders).
- Implement **fault-tolerant late fusion** with silent-video re-normalization, an ethical `INCONCLUSIVE` buffer (`[0.44, 0.56]`), and immediate SHA-256 receipts.

---

## 2. System Architecture

VeriSight AI uses a modular 4-tier architecture where FastAPI serves both the REST inference engine and the compiled React + Three.js bundle on port `8000`:

![VeriSight AI System Architecture](figures/system_architecture_diagram.png)

```mermaid
flowchart TD
    UI["Tier 1: React 19 + Three.js UI (HolographicGlobe, 3D Spectrogram, Grad-CAM, Audit Reports)"]
    API["Tier 2: FastAPI Gateway (main.py — Extension Check, 200 MB Cap, SHA-256 Digest, Static Dist)"]
    IMG["Visual Engine: EfficientNet-B0 + Layer-4 Grad-CAM + 2D FFT Spectral Analyzer"]
    VID["Temporal Engine: 16-Frame BiLSTM + 8-Frame Aggregator + Offline MediaPipe EAR/MAR"]
    AUD["Acoustic Hybrid: 64-Band Log-Mel AudioSpoofCNN + Frozen Wav2Vec 2.0 Base"]
    FUS["Tier 4: Dynamic Late Fusion (35% Visual / 35% Temporal / 30% Audio, Silent-Video Renorm)"]
    OUT["Verdict Governance: REAL-LIKE | INCONCLUSIVE [0.44, 0.56] | SPOOF-LIKE + JSON Certificate"]

    UI -->|"REST FormData"| API
    API --> IMG
    API --> VID
    API --> AUD
    IMG --> FUS
    VID --> FUS
    AUD --> FUS
    FUS --> OUT
```

---

## 3. Methodology

1. **Source-Disjoint Partitioning & Preprocessing:**
   - **Visual / Video:** Union-Find connected-component grouping over FaceForensics++ C23 source IDs across 200 videos partitioned 70/15/15 into `140` train, `28` validation, and `32` held-out test videos. `FaceCropper` expands OpenCV Haar Cascade bounding boxes by a 25% boundary margin (`224×224` RGB).
   - **Audio:** Resampled to `16 kHz` mono, centered/padded to `2.0s` (`32,000` samples), transformed into standardized `64 × 201` Log-Mel spectrograms (`n_fft=512`, `hop_length=160`).
2. **Visual & GenAI Forensics (`image_detector.py`):**
   - Loads `EfficientNet-B0` (`verisight_efficientnet_b0_ffpp_source_disjoint.pth`) for spatial deepfake probabilities and computes **Layer-4 Grad-CAM** overlays cleanly via PyTorch hooks without OpenCV dependencies at overlay render time.
   - Computes centered **2D FFT** radial spectral ratio and checkerboard high-frequency gradient scores; blends `0.7 × CNN + 0.3 × FFT_ratio` when spectral anomalies exceed calibration bounds.
3. **Temporal Video Sequence & Offline Behavioral Toolkit (`temporal_video_detector.py`, `app/forensics/`):**
   - Extracts 16 consecutive center frames, encodes `1280`-d frame vectors through frozen `EfficientNet-B0`, projects to `256`-d, and classifies via a 1-layer Bidirectional LSTM (`hidden_size=64` per direction).
   - Independently, `backend/app/forensics/` implements **MediaPipe 468-landmark** Eye Aspect Ratio (EAR) blink hysteresis and Mouth Aspect Ratio (MAR) measurement tools outputting CSV/JSON timelines (`behavior_analysis_report.json`).
4. **Dual-Domain Hybrid Acoustic Ensemble (`audio_detector.py`, `wav2vec2_model.py`):**
   - **Stream A (`AudioSpoofCNN`):** Lightweight ~75K-parameter 3-block 2D CNN trained on balanced ASVspoof 2019 LA (`1,000` train / `400` dev) with dev-calibrated threshold `0.963`.
   - **Stream B (`Wav2Vec2AudioDetector`):** Wraps frozen 94.3M-parameter `WAV2VEC2_BASE` with mean + std pooling (`1536`-d), orthogonal projection head, and frame cosine smoothness vocoder indicator, blended 50/50 at inference.
5. **Calibrated Dynamic Late Fusion (`late_fusion.py`):**
   - Fuses Visual (`0.35`), Temporal (`0.35`), and Audio (`0.30`). Automatically inspects container streams with `ffprobe`; for silent videos, re-normalizes remaining visual/temporal weights to `50% / 50%`. Probabilities inside `[0.44, 0.56]` trigger `INCONCLUSIVE`.

---

## 4. Backend & Frontend Implementation Breakdown

### 4.1 Backend Architecture (`backend/`)
- **`backend/app/main.py`:** FastAPI `2.2.0` server hosting `/health`, `/api/v1/status`, `/api/v1/models`, `/api/v1/audio/metrics`, `/api/v1/inspect` (pre-flight SHA-256 + header metadata), `/api/v1/predict/audio`, `/api/v1/predict/{modality}`, `/api/v1/predict/video/temporal`, `/api/v1/samples`, and the compiled React SPA at `/`.
- **Automated Tests (`backend/tests/`):** `test_api.py` (7 endpoint/integration tests), `test_preprocessing.py` (FaceCropper + AudioMelPreprocessor tests), and `test_wav2vec2.py` (shape & hybrid ensemble assertions) — **11/11 passing (`pytest` runtime: 16.63s)**.

### 4.2 Frontend Architecture (`frontend/`)
- **Design System & Display Ergonomics:** Obsidian-navy/electric-violet/cyber-cyan interface tailored for **15.6" Full HD (1920×1080) WVA laptop screens** under Windows 125%–150% DPI scaling, styled cleanly without external CSS runtime bloat.
- **Workspaces in `App.tsx`:**
  1. **Dashboard:** Biometric Eye SVG emblem, *"See Beyond the Fake"* hero banner, interactive Three.js **`HolographicGlobe.tsx`** centerpiece with floating modality launchers (and 2D radar WebGL fallback), modality cards, and live backend telemetry.
  2. **Analyze Media:** 1-click curated sample selector, drag-and-drop uploader, video sub-mode switcher (*16-Frame BiLSTM* vs *8-Frame Spatial Timeline*), SHA-256 inspector, plain-English sensory decoder, and rich XAI views (`ImageForensicView.tsx`, `AudioForensicView.tsx`, `SpectrogramVisualizer3D.tsx`, `VideoForensicView.tsx`, `MultimodalFusionView.tsx`).
  3. **Forensic Reports:** Immutable session SHA-256 audit log, active bitstream digest copy button, probabilistic notice, and 1-click `Export Audit Certificate (.json)`.
  4. **About / Methodology:** Mathematical architecture cards reporting genuine verified metrics.

---

## 5. Working Web Application Screenshots & Live Verification

All screenshots were captured directly from the live `127.0.0.1:8000` deployment via automated headless Microsoft Edge (WebGL enabled, zero severe console errors):

### Dashboard & Holographic Globe Centerpiece
![VeriSight Dashboard Globe](screenshots/01_dashboard_globe.png)

### Image Forensics (Authentic Face vs. GenAI Diffusion Sample + Grad-CAM)
![Image Real Grad-CAM](screenshots/02_analyze_image_real_gradcam.png)
![Image Fake Grad-CAM](screenshots/03_analyze_image_fake_gradcam.png)

### Audio Forensics (2D Log-Mel Spectrogram, 3D Acoustic Topography & Wav2Vec 2.0 Ensemble)
![Audio Spoof 2D Spectrogram](screenshots/04_analyze_audio_spoof_spectrogram.png)
![Audio Real 3D Spectrogram](screenshots/05_analyze_audio_real_3d_spectrogram.png)

### Video Temporal Timeline & Multimodal Late Fusion
![Video 8-Frame Timeline](screenshots/06_analyze_video_frame_timeline.png)
![Multimodal Late Fusion](screenshots/07_analyze_multimodal_fusion.png)

### Cryptographic Audit Reports, Methodology & FastAPI Swagger Docs
![Forensic Audit Reports](screenshots/08_forensic_reports_audit.png)
![Methodology Overview](screenshots/09_methodology_architecture.png)
![FastAPI Swagger Docs](screenshots/10_fastapi_swagger_docs.png)

### Observed Live Test Results Across Curated Benchmark Samples

| Case | Sample File | UI Verdict | Confidence (Real / Spoof) | SHA-256 Prefix |
|---|---|---|---|---|
| Image Real | `01_Authentic_Human_Face.jpeg` | **AUTHENTIC HUMAN MEDIA** | 66.5% (`66.5% / 33.5%`) | `c43c74b5def9c46c474f...` |
| Image Fake | `07_Synthetic_GenAI_Face_Sample.png` | **SYNTHETIC AI GENERATION** | 63.3% (`36.7% / 63.3%`) | `d2ef01ab90d3cce9f21c...` |
| Audio Spoof | `03_AI_Synthesized_Spoof_Voice.flac` | **SYNTHETIC AI GENERATION** | 71.6% (`28.4% / 71.6%`) | `527097c07f55320918a6...` |
| Audio Real | `02_Authentic_Human_Voice.flac` | **AUTHENTIC HUMAN MEDIA** | 76.5% (`76.5% / 23.5%`) | `5121b5c569bcd1c695f6...` |
| Video Real (16-fr BiLSTM) | `05_Video_Deepfake_Investigation.mp4` | **AUTHENTIC HUMAN MEDIA** | 76.0% (`76.0% / 24.0%`) | `8b849bcc86cd2e61e9e1...` |
| Video Fake (8-fr Spatial) | `06_Multimodal_Video_Sample.mp4` | **SYNTHETIC AI GENERATION** | 80.3% (`19.7% / 80.3%`) | `d093727b13b485083e43...` |
| Video Fake (Late Fusion) | `06_Multimodal_Video_Sample.mp4` | **SYNTHETIC AI GENERATION** | 70.3% (`29.7% / 70.3%`) | `d093727b13b485083e43...` |

---

## 6. Quantitative Achievements & Evaluation Summary

![Empirical Benchmarks Overview](figures/empirical_benchmarks_overview.png)

| Pipeline / Checkpoint | Evaluation Split (Genuine Zero-Leakage) | Accuracy | ROC-AUC | Detailed Metrics |
|---|---|---|---|---|
| **Visual: EfficientNet-B0** | FaceForensics++ C23 Val (`n = 28` videos) | **82.14%** | **91.84%** | Best validation checkpoint selection (Epochs 9–10) |
| **Visual: EfficientNet-B0** | FaceForensics++ C23 Test (`n = 32` videos) | **68.75%** | **73.83%** | Fake Prec: 87.50% · Fake Recall: 43.75% · Fake F1: 58.33% |
| **Temporal: 16-Frame BiLSTM** | FaceForensics++ C23 Test (`n = 32` videos) | **93.75%** | **98.44%** | Fake Prec: 88.89% · Fake Recall: 100.0% · Fake F1: 94.12% |
| **Audio: AudioSpoofCNN** | ASVspoof 2019 LA Dev (`n = 400` clips) | **91.50%** | **96.60%** | PR-AUC: 97.18% · Approx EER: **9.5%** · Dev Threshold: `0.963` |
| **Test Suite (`pytest`)** | `backend/tests/` (`11` test cases) | **11 / 11** | **100% Pass** | Executed cleanly in `16.63s` on CPU |

---

## 7. Strengths & Limitations

### 7.1 Strengths
- **Strict Source-Disjoint Splitting:** Prevents actor identity leakage between training, validation, and held-out test sets in FaceForensics++ experiments.
- **Temporal Boost Over Static Inspection:** Adding the Bidirectional LSTM improves held-out video accuracy from `68.75%` (single-frame EfficientNet-B0) to `93.75%` (`0.9844` ROC-AUC).
- **Rich Visual & Acoustic Explainability:** Provides Layer-4 Grad-CAM overlays, 2D/3D Log-Mel spectrograms, per-frame risk timelines, and plain-English diagnostic context.
- **Silent-Video Resilient Late Fusion:** Dynamically excludes missing audio channels via `ffprobe` rather than crashing or injecting dummy zeros.
- **Ethical Uncertainty Margin & Local Privacy:** Runs locally without external API data exfiltration, enforces the `[0.44, 0.56]` `INCONCLUSIVE` buffer, and attaches SHA-256 chain-of-custody hashes to every result.

### 7.2 Honest Limitations
- **Small Visual/Temporal Benchmark Sample Size:** Trained and evaluated on a compact 200-video FaceForensics++ C23 subset (`32` held-out test videos; BiLSTM `best_validation_auc = 1.0`), which does not yet establish generalization across unseen in-the-wild generators.
- **Isolated Spatial Image Recall Asymmetry:** On the 32-video FF++ test split, static EfficientNet-B0 achieved `43.75%` fake recall, demonstrating that isolated frame classifiers alone under-detect subtle manipulations compared with sequence modeling.
- **Heuristic Acoustic & Frequency Layers:** While `AudioSpoofCNN` was trained directly on ASVspoof 2019 LA, `Wav2Vec2AudioDetector` pairs frozen `WAV2VEC2_BASE` features with an orthogonally initialized MLP head and heuristic cosine smoothness scoring rather than task-fine-tuned weights; `2D FFT` blending weights and `VeriSight_AI_CrossDataset_Evaluation.ipynb` (`Celeb-DF v2` simulation) likewise require unsimulated cross-dataset fine-tuning.
- **Offline Behavioral Module Separation:** MediaPipe 468-point EAR/MAR blink and lip-activity scripts under `backend/app/forensics/` execute reliably via CLI/batch scripts but are not yet automatically fused into live `/api/v1/predict/video` responses.
- **Social-Media Compression Sensitivity:** Lossy H.264/JPEG recompression attenuates high-frequency spatial and spectral signals.

---

## 8. Conclusion & Future Scope

VeriSight AI establishes an end-to-end, reproducible, explainable multimodal forensic platform spanning computer vision, temporal deep learning, acoustic signal processing, cryptographic auditability, and interactive 3D web visualization on standard CPU hardware.

**Future Work:**
1. Fine-tune the `Wav2Vec 2.0` classification projection head directly on combined ASVspoof 2019 LA, WaveFake, and In-The-Wild vocoder splits alongside unsimulated Celeb-DF v2 and Diffusion visual evaluations.
2. Integrate MediaPipe 468-landmark EAR/MAR blink telemetry directly into the live `/api/v1/predict/video/temporal` and `/api/v1/predict/fusion` API payloads.
3. Expand robustness benchmarking across lossy WhatsApp/YouTube re-compression bitrate profiles.
