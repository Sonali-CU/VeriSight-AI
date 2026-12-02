# VeriSight AI: An Explainable Multimodal Deepfake Detection System for Digital Forensics and Cybersecurity

[![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688.svg?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![PyTorch](https://img.shields.io/badge/PyTorch-2.15+-EE4C2C.svg?style=for-the-badge&logo=pytorch&logoColor=white)](https://pytorch.org)
[![React 19](https://img.shields.io/badge/React-19.3-61DAFB.svg?style=for-the-badge&logo=react&logoColor=black)](https://react.dev)
[![Three.js](https://img.shields.io/badge/Three.js-WebGL_3D-black.svg?style=for-the-badge&logo=three.js&logoColor=white)](https://threejs.org)
[![Vite](https://img.shields.io/badge/Vite-8.3-646CFF.svg?style=for-the-badge&logo=vite&logoColor=white)](https://vitejs.dev)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.9-3178C6.svg?style=for-the-badge&logo=typescript&logoColor=white)](https://www.typescriptlang.org)
[![Academic Project](https://img.shields.io/badge/Chanakya_University-BCA_Capstone_2026-0284C7.svg?style=for-the-badge)](https://chanakyauniversity.edu.in)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=for-the-badge)](docs/VeriSight_AI_Project_Report.md)

---

## Academic Metadata & Authorship
- **Institution:** Chanakya University, Bengaluru, India
- **Department:** School of Engineering — Department of Computer Science & Applications
- **Program:** Bachelor of Computer Applications (BCA) — Batch 2023–2027
- **Author / Student:** Sonali Gupta (Register No: `CU23BCA0060A`)
- **Project Supervisor:** Dr. Bharath Setturu
- **Academic Year:** 2026–2027

---

## Executive Overview
**VeriSight AI** is a digital forensic inspection platform engineered to detect facial, temporal, and acoustic deepfake manipulations alongside generative AI synthesis on local hardware. Combining convolutional vision backbones, recurrent sequence analysis, speech forensics, explainable XAI overlays, and SHA-256 chain-of-custody receipts, VeriSight AI integrates **four synchronized forensic capabilities**:

1. **Dual-Domain Visual CNN (`EfficientNet-B0` + 2D FFT):** Evaluates spatial facial artifacts paired with Layer-4 **Grad-CAM** attention heatmaps and centered 2D Fast Fourier Transform frequency telemetry.
2. **Temporal Video Sequence (`16-Frame BiLSTM`) & Behavioral Forensics:** Processes 16 consecutive frames over EfficientNet embeddings using a Bidirectional LSTM (`TemporalLSTM`), alongside an offline **MediaPipe** 468-landmark Eye Aspect Ratio (EAR blink hysteresis) and Mouth Aspect Ratio (MAR) behavioral analysis toolkit (`backend/app/forensics/`).
3. **Hybrid Acoustic Forensics (`AudioSpoofCNN` + `Wav2Vec 2.0`):** Combines a custom CPU-trained 64-band Log-Mel CNN (~75K params, trained on **ASVspoof 2019 Logical Access**) with frozen self-supervised `WAV2VEC2_BASE` representations and vocoder frame-smoothness telemetry.
4. **Calibrated Dynamic Late Fusion & Cryptographic Custody:** Synthesizes visual (`35%`), temporal (`35%`), and acoustic (`30%`) streams with automatic `ffprobe` silent-video re-normalization (`50% / 50%`), an ethical `INCONCLUSIVE` buffer (`[0.44, 0.56]`), and immediate SHA-256 digest generation.

---

## Interactive 3D Cybersecurity Forensic Interface

Engineered for **15.6-inch Full HD (1920x1080) WVA laptop displays** using **React 19 + Three.js / React Three Fiber** and served directly alongside the FastAPI backend:

### 1. Command Dashboard & Interactive 3D Holographic Globe
Orbitable Three.js global sensor network with lat/long orbital rings, scanning pulse animation, WebGL radar fallback, biometric eye branding, and 1-click modality cards:
![VeriSight AI Dashboard and 3D Globe](docs/screenshots/01_dashboard_globe.png)

### 2. Visual Forensics: Grad-CAM Attention & 2D FFT Spectral Screening
Side-by-side and interactive alpha-overlay Grad-CAM maps pinpointing discriminative facial regions on real and synthetic images:
![Image Forensics Grad-CAM](docs/screenshots/02_analyze_image_real_gradcam.png)

### 3. Acoustic Forensics: 2D Log-Mel Heatmap, 3D Topography & Wav2Vec 2.0 Hybrid
Inspect time-frequency Mel bands in interactive 2D/3D views alongside Log-Mel CNN, Wav2Vec 2.0 smoothness telemetry, RMS energy, ZCR, and spectral centroid metrics:
![Audio Forensics 2D Spectrogram](docs/screenshots/04_analyze_audio_spoof_spectrogram.png)
![Audio Forensics 3D Topography](docs/screenshots/05_analyze_audio_real_3d_spectrogram.png)

### 4. Multimodal Late Fusion & Cryptographic SHA-256 Audit Certificates
Frame timeline distributions, dynamic weighted convergence across visual/temporal/audio streams, and tamper-evident JSON audit certificate export:
![Multimodal Late Fusion View](docs/screenshots/07_analyze_multimodal_fusion.png)
![Forensic Reports Audit Log](docs/screenshots/08_forensic_reports_audit.png)

---

## Empirical Benchmark Results (Verified, Zero Fabrication)

All reported metrics reflect genuine saved training checkpoints and held-out evaluations under **source-disjoint partitioning** (zero actor or speaker identity overlap across splits):

| Modality / Pipeline | Evaluation Benchmark Split | Accuracy | ROC-AUC | Equal Error Rate (EER) | Additional Verified Metrics |
|---|---|:---:|:---:|:---:|---|
| **Visual: EfficientNet-B0 (Val)** | FaceForensics++ C23 Val (`n = 28` videos) | **82.14%** | **91.84%** | — | Best source-disjoint validation checkpoint |
| **Visual: EfficientNet-B0 (Test)** | FaceForensics++ C23 Test (`n = 32` videos) | **68.75%** | **73.83%** | — | Fake Precision: **87.50%** · Recall: **43.75%** · F1: **58.33%** |
| **Temporal: 16-Frame BiLSTM** | FaceForensics++ C23 Test (`n = 32` videos) | **93.75%** | **98.44%** | — | Fake Precision: **88.89%** · Recall: **100.0%** · F1: **94.12%** |
| **Audio: AudioSpoofCNN** | ASVspoof 2019 LA Dev (`n = 400` clips) | **91.50%** | **96.60%** | **9.5%** | PR-AUC: **97.18%** · Spoof F1: **90.86%** · Threshold: `0.963` |
| **Backend Automated Suite** | `pytest backend/tests` (`11` test cases) | **11 / 11** | — | — | Executed cleanly on CPU (`16.63s`) |

---

## Forensic Evaluation Charts & Acoustic Comparisons

![VeriSight Empirical Benchmarks and Spectrograms](docs/figures/empirical_benchmarks_overview.png)

---

## System Architecture & Data Flow

![VeriSight AI End-to-End Architecture](docs/figures/system_architecture_diagram.png)

```mermaid
flowchart TD
    A[Ingested Media: Image / Video / Audio] --> B[Pre-Flight Validation & SHA-256 Digest]
    B --> C{Modality & Mode Router}

    C -->|Image Stream| D[EfficientNet-B0 Spatial CNN + 2D FFT Spectral Analyzer]
    D --> E[Layer-4 Grad-CAM Heatmap Overlay]

    C -->|Video Temporal| F[16-Frame Center Sequence -> EfficientNet 1280-d -> BiLSTM]
    C -->|Video Spatial| G[8-Frame Uniform Sampler -> Per-Frame Risk Timeline]
    C -->|Offline Forensics| H[MediaPipe 468-pt EAR Blink & MAR Behavioral Scripts]

    C -->|Audio Stream| I[16 kHz Mono / 2.0s Window -> 64-Band Log-Mel + Wav2Vec 2.0 Base]

    E --> J[Calibrated Dynamic Late Fusion: 35% Visual / 35% Temporal / 30% Audio]
    F --> J
    I --> J

    J --> K{Decision Boundary Logic}
    K -->|Spoof >= 0.56| L[SPOOF-LIKE / HIGH RISK]
    K -->|Spoof <= 0.44| M[REAL-LIKE / AUTHENTIC]
    K -->|0.44 - 0.56| N[INCONCLUSIVE / HUMAN REVIEW REQUIRED]

    L --> O[JSON Audit Certificate & Interactive 3D Evidence Lab]
    M --> O
    N --> O
```

---

## REST API Specification

FastAPI serves both REST API endpoints and OpenAPI Swagger documentation at `http://127.0.0.1:8000/docs`:

| Method | Endpoint | Description | Key Response Fields |
|---|---|---|---|
| `GET` | `/health` | System & checkpoint health check | `status`, `service`, `model_status`, `active_modalities` |
| `GET` | `/api/v1/status` | Gateway & documentation status | Version, frontend URL, Swagger UI & health URLs |
| `GET` | `/api/v1/models` | Registered model inventory | Modality, trained status, architecture, `weights_path` |
| `GET` | `/api/v1/audio/metrics` | Empirical ASVspoof 2019 LA evaluation metrics | Accuracy, ROC-AUC, EER, confusion matrix, epoch history, limitations |
| `POST` | `/api/v1/inspect` | Pre-flight integrity inspection (no prediction) | File size, format headers, immediate 64-char SHA-256 checksum |
| `POST` | `/api/v1/predict/image` | Image inspection (`JPG`, `PNG`, `WEBP`) | Verdict, probabilities, 2D FFT spectral telemetry, Grad-CAM base64, SHA-256 |
| `POST` | `/api/v1/predict/audio` | Audio deepfake hybrid (`WAV`, `MP3`, `FLAC`, `M4A`, `OGG`) | Ensemble verdict, CNN + Wav2Vec2 breakdown, vocoder telemetry, 32x50 Mel grid |
| `POST` | `/api/v1/predict/video` | 8-frame uniform spatial aggregator (`MP4`, `MOV`, `AVI`) | Per-frame `frame_results` risk array, average probabilities, SHA-256 |
| `POST` | `/api/v1/predict/video/temporal` | 16-frame Temporal BiLSTM classifier | Sequence prediction (`REAL`/`FAKE`), confidence, SHA-256 |
| `POST` | `/api/v1/predict/fusion` | Multimodal video late fusion engine | Composite verdict, dynamic weights (`ffprobe` audio check), sub-analyses |
| `GET` | `/api/v1/samples` | Lists curated evaluation samples in `demo_samples/` | Filename, modality, size in bytes |

---

## Repository Structure

```text
VeriSight_AI_v2/
├── backend/
│   ├── app/
│   │   ├── audio/                      # AudioSpoofCNN, AudioDataset, CPU trainer, Wav2Vec2AudioDetector
│   │   ├── forensics/                  # MediaPipe 468-pt EAR/MAR behavioral scripts & audio_preprocessing
│   │   ├── inference/                  # image_detector, video_detector, temporal_video_detector, audio_detector, late_fusion
│   │   ├── preprocessing/              # FaceCropper (25% margin), AudioMelPreprocessor, batch pipeline
│   │   ├── config.py                   # Project root, 200 MB upload cap, allowed extensions
│   │   ├── main.py                     # FastAPI application, REST endpoints & SPA static serving
│   │   ├── model_registry.py           # Reads configs/model_registry.json
│   │   └── schemas.py                  # Pydantic v2 response schemas
│   ├── tests/                          # Automated unit & integration tests (test_api, test_preprocessing, test_wav2vec2 - 11/11 passing)
│   ├── requirements.txt                # Core FastAPI runtime dependencies
│   └── requirements-training.txt       # Model training & evaluation packages
├── configs/
│   ├── drive_layout.json
│   └── model_registry.json             # Active checkpoint registry & audio metrics
├── dataset_manager/                    # Dataset discovery, approval-gated download & split validator
├── docs/
│   ├── VeriSight_AI_Project_Report.pdf # Full 10-page illustrated academic & technical evaluation report
│   ├── VeriSight_AI_Project_Report.md  # Markdown version of the project report
│   ├── VeriSight_AI_Master_Project_Presentation.pptx
│   ├── figures/                        # System architecture diagram, empirical benchmark overview, ROC & spectrogram plots
│   └── screenshots/                    # High-resolution captures of live working web UI & Swagger docs
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── 3d/                     # HolographicGlobe.tsx, Clean3DVisualizer.tsx, SpectrogramVisualizer3D.tsx
│   │   │   ├── AnalysisHistoryDrawer.tsx
│   │   │   ├── AudioForensicView.tsx
│   │   │   ├── ImageForensicView.tsx
│   │   │   ├── MultimodalFusionView.tsx
│   │   │   └── VideoForensicView.tsx
│   │   ├── types/index.ts
│   │   ├── App.tsx                     # 4-workspace forensic web UI (Dashboard, Analyze Media, Reports, Methodology)
│   │   └── style.css                   # Responsive 15.6" FHD obsidian-violet stylesheet
│   ├── package.json                    # React 19, Three.js / R3F, Lucide, TypeScript, Vite
│   └── vite.config.ts
├── models/
│   ├── audio/                          # verisight_audio_cnn_cpu.pth, training history & ASVspoof dev metrics
│   ├── face_landmarker/                # face_landmarker.task (MediaPipe)
│   ├── image/                          # verisight_efficientnet_b0_ffpp_source_disjoint.pth
│   └── video/                          # verisight_temporal_lstm_best.pth
├── notebooks/                          # Source-disjoint training, preprocessing & cross-dataset evaluation notebooks
├── generate_presentation.py            # Automated PowerPoint presentation generator
├── generate_ui_evaluation_report.py    # Headless browser PDF evaluation utility
├── run_demo.bat                        # Windows 1-click startup script
├── run_demo.py                         # Unified local launcher + Cloudflare public HTTPS tunnel
├── run_local_demo.py                   # Offline forensic audit demo script
├── .gitignore                          # Excludes .venv, node_modules, runtime binaries & large caches
└── README.md                           # Project overview & documentation
```

---

## Quickstart & Installation

### Prerequisites
- **Python 3.11 – 3.13**
- **Node.js 20 LTS+**
- **ffmpeg / ffprobe** in system `PATH` (for video audio demuxing in Multimodal Late Fusion)

### 1. Clone the Repository
```bash
git clone https://github.com/Sonali-CU/VeriSight-AI.git
cd VeriSight-AI
```

### 2. Unified One-Click Launch (Recommended)
Run the FastAPI server (serving both API + compiled production UI at `http://localhost:8000`) cleanly in one step:
```powershell
.\.venv\Scripts\python.exe -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
```
*(Or execute `python run_demo.py` / `run_demo.bat` to launch local serving alongside an optional Cloudflare CA-signed public HTTPS tunnel).*

### 3. Development Mode (Separate Frontend & Backend)
```powershell
# Terminal 1: FastAPI Backend
.\.venv\Scripts\Activate.ps1
pip install -r backend/requirements.txt
uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --reload

# Terminal 2: Vite Frontend Dev Server
cd frontend
npm install
npm run dev
```
Open `http://localhost:8000` (production bundled UI) or `http://localhost:5173` (Vite HMR dev server).

### 4. Run Automated Backend Test Suite
```powershell
.\.venv\Scripts\python.exe -m pytest backend/tests -v
```

---

## Academic Project Deliverables

- **Full Project Documentation Report (`.pdf`):** [docs/VeriSight_AI_Project_Report.pdf](docs/VeriSight_AI_Project_Report.pdf) — Complete engineering report covering problem statement, 4-tier architecture diagram, methodology, frontend/backend modules, live working web screenshots, verified benchmark results, honest strengths/limitations, and conclusion.
- **Markdown Project Report (`.md`):** [docs/VeriSight_AI_Project_Report.md](docs/VeriSight_AI_Project_Report.md) — GitHub-readable Markdown edition with embedded diagrams and screenshots.
- **Presentation Slides (`.pptx`):** [docs/VeriSight_AI_Master_Project_Presentation.pptx](docs/VeriSight_AI_Master_Project_Presentation.pptx) — 14-slide defense presentation with speaker notes generated via `generate_presentation.py`.

---

## Ethical AI Governance & Disclaimer

VeriSight AI is built strictly as a **human-in-the-loop decision-support system** for digital forensics and academic research:
- **Probabilistic Verdicts:** Outputs calibrated probability signals (`REAL-LIKE`, `SPOOF-LIKE`, `INCONCLUSIVE`) rather than deterministic legal accusations.
- **Inconclusive Safety Buffer:** Composite scores inside `[0.44, 0.56]` explicitly flag cases for secondary human examiner review.
- **Local Privacy:** Uploaded media is processed transiently in local memory and cleaned immediately after inference without third-party cloud transmission.

---

## License

This project is released for academic and cybersecurity research under the **MIT License**.
