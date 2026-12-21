# VeriSight AI — Explainable Multimodal Deepfake & Generative AI Forensics

[![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688.svg?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![PyTorch](https://img.shields.io/badge/PyTorch-CPU_Ready-EE4C2C.svg?style=for-the-badge&logo=pytorch&logoColor=white)](https://pytorch.org)
[![React 19](https://img.shields.io/badge/React-19.3-61DAFB.svg?style=for-the-badge&logo=react&logoColor=black)](https://react.dev)
[![Three.js](https://img.shields.io/badge/Three.js-WebGL_3D-black.svg?style=for-the-badge&logo=three.js&logoColor=white)](https://threejs.org)
[![Docker](https://img.shields.io/badge/Docker-HF_Spaces_Ready-2496ED.svg?style=for-the-badge&logo=docker&logoColor=white)](Dockerfile)
[![Pytest](https://img.shields.io/badge/Tests-21%2F21_Passing-10B981.svg?style=for-the-badge)](backend/tests)
[![Chanakya University](https://img.shields.io/badge/Chanakya_University-BCA_Capstone_2026-0284C7.svg?style=for-the-badge)](docs/VeriSight_AI_Project_Report_40Pages.docx)

---

## Academic Authorship & Supervision
- **Institution:** Chanakya University, Bengaluru, India — School of Engineering (Computer Science & Applications)
- **Program:** Bachelor of Computer Applications (BCA) — Batch 2023–2027
- **Student Investigator:** Sonali Gupta (`CU23BCA0060A`)
- **Project Supervisor:** Dr. Bharath Setturu

---

## Executive Overview

**VeriSight AI** is a privacy-first, CPU-deployable multimodal forensic workbench that inspects **Images**, **Voice/Audio**, **Video Sequences**, and **Combined Audio-Visual Fusion** clips for both traditional facial manipulations and modern generative AI synthesis (`Midjourney`, `SDXL`, `FLUX`, `GPT-Image`, neural speech vocoders).

Instead of printing an unexplainable black-box percentage, VeriSight's **Dual-Evidence Engine** evaluates and displays:
1. **Technical Proof Supporting Authenticity (Left / Emerald Card):** `1/f` radial camera diffraction slopes, optical shot-noise kurtosis, organic glottal bandwidth (`>4 kHz`), and lighting continuity coherence.
2. **Technical Proof Indicating Fake / AI Synthesis (Right / Magenta Card):** `2D Hann-FFT` spectral energy excess (`>0.72`), generative diffusion probabilities, Log-Mel vocoder nulls, Wav2Vec 2.0 smoothness anomalies, and sequential facial boundary flicker.
3. **Plain-English Conclusion Box:** Connects measured metrics directly to an everyday human verdict across 4 calibrated categories (`AUTHENTIC_REAL`, `FACIAL_DEEPFAKE`, `AI_GENERATED`, or `INCONCLUSIVE` inside `[0.44, 0.56]`).
4. **Clean Multi-Tab Workbench:** Separate dedicated tabs (`Overview`, `Image`, `Audio`, `Video`, `Fusion`, `10v10 Eval`, `How It Works`) with full-width proof panels, model-agnostic controls, and dynamic backend explanations via `GET /api/v1/system/overview`.

---

## Software Development Life Cycle (SDLC)

![VeriSight AI Agile-Iterative SDLC Diagram](docs/figures/fig_sdlc_lifecycle.png)

```mermaid
flowchart LR
    P1["Phase 1: Requirements &<br/>Threat Modeling"] --> P2["Phase 2: Source-Disjoint<br/>Data & Ethical Governance"]
    P2 --> P3["Phase 3: Multi-Domain<br/>Neural & Physics Modeling"]
    P3 --> P4["Phase 4: Dual-Proof API &<br/>Multi-Tab React UI Build"]
    P4 --> P5["Phase 5: 80-Clip Held-Out<br/>& 21/21 Pytest Verification"]
    P5 --> P6["Phase 6: Docker Packaging,<br/>Docs & Cloud Deployment"]
    P5 -.->|"Compression & Threshold Calibration"| P2
    P5 -.->|"Guardrail & UI Feedback"| P3
```

---

## End-to-End Runtime Workflow & System Architecture

![VeriSight AI End-to-End Runtime Workflow](docs/figures/fig_runtime_workflow.png)

![VeriSight AI 4-Tier System Architecture](docs/figures/fig_v2_system_architecture.png)

```mermaid
flowchart TD
    U[Multi-Tab Client: Overview / Image / Audio / Video / Fusion] --> G[FastAPI Gateway + SHA-256 Digest + 200 MB Guard]
    G -->|Image| I[1.45x Haar Face-ROI -> EfficientNet-B0 + 2570-d GenAI + 2D Hann-FFT + Grad-CAM]
    G -->|Audio| A[16 kHz Mono -> 45% Log-Mel CNN + 55% Wav2Vec 2.0 + 3D Mel Mesh]
    G -->|Video| V[16-Frame Sequential cap.grab -> Face-ROI BiLSTM + Keyframe GenAI Probe]
    G -->|Fusion| F[ffprobe Audio Check -> Dynamic 35% Vis / 35% Temp / 30% Audio or 50/50 Silent]

    I --> D1[Dual Evidence Builder: real_evidence + fake_evidence]
    A --> D1
    V --> D1
    F --> D1

    D1 --> B{Score Boundary Guard}
    B -->|"<= 0.44"| R[AUTHENTIC_REAL]
    B -->|"0.44 - 0.56"| M[INCONCLUSIVE / Human Review]
    B -->|">= 0.56"| S[FACIAL_DEEPFAKE / AI_GENERATED]

    R --> OUT[Plain-English Conclusion + Full-Width Forensics + JSON SHA-256 Audit Receipt]
    M --> OUT
    S --> OUT
```

---

## Multi-Tab Forensic Web Interface Captures

### 1. Overview Tab — 3D Threat Sensor Matrix & Platform Pillars
Dedicated navigation tabs (`Overview`, `Image`, `Audio`, `Video`, `Fusion`, `10v10 Eval`, `How It Works`) with an orbitable Three.js global sensor network and clean entry points:
![Multi-Tab Overview Interface](docs/screenshots/v24_overview.png)

### 2. Image Lab — Dual Technical Proof, Plain-English Verdict & Grad-CAM (`GenAI Render`)
Evaluating `07_ChatGPT_AI_Render.png` flags **`AI_GENERATED` (`86.5%` confidence)** via `2D FFT` high-frequency excess (`0.814 > 0.72`), flattened radial decay (`-41.8 dB`), and Grad-CAM spatial saliency spanning the full screen:
![Image Tab Verdict and Dual Evidence](docs/screenshots/v24_image_banner_proof.png)
![Image Tab Plain-English Audit and Grad-CAM](docs/screenshots/v24_image_gradcam.png)

### 3. Voice & Audio Lab — Acoustic Hybrid Proof & Interactive 3D Frequency Mesh (`Cloned Voice`)
Blends `45%` 64-band Log-Mel 2D-CNN with `55%` Wav2Vec 2.0 speech transitions on `03_AI_Synthesized_Spoof_Voice.flac` (**`91.7% AI_GENERATED`**), uncovering neural vocoder cutoffs (`10.1% > 4 kHz`) alongside an interactive 3D Mel surface:
![Audio Tab Verdict and Dual Signals](docs/screenshots/v24_audio_banner_proof.png)
![Audio Tab Plain-English Explanation and 3D Topography](docs/screenshots/v24_audio_3d_proof.png)

### 4. Video Sequence Lab — 16-Frame Temporal Continuity & Keyframe Scan (`Deepfake Swap`)
Detects `73.9%` temporal boundary drift and `75.8%` keyframe diffusion anomalies despite seamless `0.995` consecutive lighting coherence:
![Video Tab Dual Temporal Proof and Player](docs/screenshots/v24_video_proof.png)

### 5. Multimodal Fusion Lab — Dynamic 3-Stream Convergence & Chain-of-Custody (`Manipulated AV Clip`)
Combines Visual (`86.5%` @ `35%`), Temporal (`75.8%` @ `35%`), and Acoustic (`81.4%` @ `30%`) risk -> **`81.2% SPOOF-LIKE`** with instant SHA-256 JSON export:
![Fusion Tab 3-Stream Synthesis and Audit](docs/screenshots/v24_fusion_proof.png)

### 6. Held-Out 10 Real vs. 10 Fake Benchmark Matrix (`10v10 Eval`)
Explore all `80` held-out clips across all four modalities and click **Inspect Live** to open any item directly inside its dedicated workbench tab:
![Held-Out 10v10 Benchmark Matrix](docs/screenshots/v24_eval_matrix.png)

---

## Verified Empirical Benchmark Results (`80` Held-Out Clips + Specialist Cohorts)

All models were trained and evaluated under strict **source-disjoint splits** (zero speaker, identity, or generation-seed overlap).

### Held-Out 10 Real vs. 10 Fake Evaluation Suite (`n = 80`)

| Modality Track | Held-Out Suite | Accuracy | ROC-AUC | TP / TN / FP / FN | Key Observation |
|---|---|:---:|:---:|:---:|---|
| **Image** | 10 Real + 10 Fake | **95.0%** | **0.98** | `10 / 9 / 1 / 0` | Catches unseen SDXL, Midjourney v6, FLUX.1-dev & GPT-Image |
| **Audio** | 10 Real + 10 Fake | **85.0%** | **0.94** | `8 / 9 / 1 / 2` | Generalizes to unseen ASVspoof LA (`A08–A18`) TTS/VC vocoders |
| **Video Only** | 10 Real + 10 Fake | **60.0%** | **0.71** | `8 / 4 / 6 / 2` | Heavy H.264 video compression triggers FP on real camera clips |
| **AV Fusion** | 10 Real + 10 Fake | **80.0%** | **0.93** | `8 / 8 / 2 / 2` | **+20.0% accuracy & +0.22 AUC rescue** over Video Only (`FP: 6 -> 2`) |

![Held-Out 10v10 Benchmark Chart](docs/figures/fig_v23_eval_bank_10v10.png)
![Held-Out 80-Clip Confusion Matrices](docs/figures/fig_doc_confusion_matrices_80.png)
![Score Separation and Inconclusive Zone](docs/figures/fig_doc_score_separation_80.png)

### Larger Specialist Benchmarks & Quality Verification
- **Dual-Scale GenAI Vision (`N = 138` strictly unseen test slice):** **0.9682 ROC-AUC** with JPEG `Q85` resilience (`fig_v2_genai_benchmarks.png`).
- **Hybrid Acoustic Ensemble (`N = 390` unseen ASVspoof LA `A07–A19`):** **0.9819 ROC-AUC · 5.38% EER · 93.33% Accuracy** (`fig_v2_audio_unseen_attacks.png`).
- **Temporal 16-Frame BiLSTM (`FaceForensics++ C23` held-out test `n = 32`):** **93.75% Accuracy · 0.9844 ROC-AUC**.
- **Automated Verification Suite (`pytest backend/tests -v`):** **21 / 21 Passing**.
- **External Benchmark Governance (`nuriachandra/Deepfake-Eval-2024`):** Verified `HTTP 200` metadata + `HTTP 403` awaiting author review under `CC-BY-SA-4.0` eval-only isolation (`dataset_manager/dataset_registry.json`).

![Specialist GenAI Cohort Benchmarks](docs/figures/fig_v2_genai_benchmarks.png)
![Unseen ASVspoof Audio Ablation](docs/figures/fig_v2_audio_unseen_attacks.png)

---

## REST API Contract (`http://127.0.0.1:8000/docs`)

| Method | Endpoint | Purpose & Key Returned Data |
|---|---|---|
| `GET` | `/health` | Engine readiness & loaded modality list |
| `GET` | `/api/v1/system/overview` | Dynamic plain-language + backend architecture stages, 80-sample summary & DF-Eval-2024 status |
| `POST` | `/api/v1/inspect` | Pre-flight `SHA-256` checksum and container metadata (zero ML overhead) |
| `POST` | `/api/v1/predict/image` | Spatial + GenAI + 2D FFT prediction with Grad-CAM & Dual Proof |
| `POST` | `/api/v1/predict/audio` | `45/55` Log-Mel + Wav2Vec 2.0 prediction with 3D Mel surface & Dual Proof |
| `POST` | `/api/v1/predict/video/temporal` | 16-frame Face-ROI BiLSTM + keyframe GenAI prediction & Dual Proof |
| `POST` | `/api/v1/predict/fusion` | Dynamic `35/35/30` (or `50/50` silent) AV Fusion & SHA-256 custody receipt |
| `GET` | `/api/v1/eval/bank` | Returns curated `80`-item held-out bank manifest & aggregate confusion stats |
| `POST` | `/api/v1/eval/run-batch` | Live 20-clip evaluation runner per modality (`image`, `audio`, `video`, `fusion`) |

---

## Repository Structure

```text
VeriSight_AI_v2/
├── backend/
│   ├── app/
│   │   ├── audio/                      # AudioSpoofCNN (64-band Log-Mel), Wav2Vec2AudioDetector & trainers
│   │   ├── forensics/                  # explainability.py, genai_features.py, build/run_eval_bank.py, MediaPipe EAR/MAR
│   │   ├── inference/                  # image_detector, audio_detector, video_detector, temporal_video_detector, late_fusion
│   │   ├── config.py                   # Upload dir, 200 MB cap, extension allowlist
│   │   ├── main.py                     # FastAPI REST endpoints + compiled React static delivery
│   │   └── schemas.py                  # Pydantic v2 validation schemas
│   ├── tests/                          # 21 automated pytest integration & unit tests (21/21 passing)
│   └── requirements.txt                # Core FastAPI server dependencies
├── configs/                            # Active checkpoint registry (model_registry.json)
├── dataset_manager/                    # Dataset provenance & gated dataset status (dataset_registry.json)
├── docs/
│   ├── VeriSight_AI_Project_Report_40Pages.docx  # Complete 40-page illustrated capstone report
│   ├── VeriSight_AI_Presentation.pptx            # 10-slide presentation deck with 1 live demo sample per model
│   ├── VeriSight_AI_Presentation_Script.md       # Word-for-word 10-minute presentation & demo script
│   ├── figures/                                  # SDLC, runtime workflow, architecture, confusion & ROC charts
│   └── screenshots/                              # High-res multi-tab UI captures (v24_*.png)
├── frontend/
│   ├── src/
│   │   ├── components/3d/              # HolographicGlobe.tsx, SpectrogramVisualizer3D.tsx
│   │   ├── components/                 # DualEvidenceSection, VerdictBanner, Image/Audio/Video/Fusion views, EvidencePanel
│   │   ├── App.tsx                     # 7-Tab multi-tab workbench controller
│   │   └── style.css                   # Responsive dark-cybersecurity stylesheet
│   └── package.json                    # React 19, Three.js / R3F, Lucide, TypeScript, Vite
├── models/                             # Saved CPU-compatible PyTorch & MediaPipe model checkpoints
├── Dockerfile                          # Multi-stage Node 20 + Python 3.12 CPU container (port 7860 / $PORT)
├── requirements-docker.txt             # Production CPU Python dependency manifest
├── generate_sdlc_diagram.py            # Generates SDLC & runtime workflow figures
├── generate_40page_report.py           # Generates 40-page illustrated Word report
├── generate_presentation_clean.py      # Generates 10-slide presentation deck
└── README.md                           # Project documentation
```

---

## Local Run & Free Cloud Deployment Guide

### 1. Local Launch (Windows PowerShell)
```powershell
git clone https://github.com/Sonali-CU/VeriSight-AI.git
cd VeriSight-AI
.\.venv\Scripts\python.exe -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
```
Open **`http://127.0.0.1:8000`** in your browser (`http://127.0.0.1:8000/docs` for Swagger API).

### 2. Local Docker Container
```bash
docker build -t verisight-ai .
docker run -p 8080:8080 verisight-ai
```
Open **`http://localhost:8080`**.

### 3. Deploy Free 24/7 Without Any Credit Card (`Leapcell` — Up to `4 GB RAM`)
Because VeriSight loads full `PyTorch + EfficientNet + BiLSTM + Wav2Vec 2.0` (`>512 MB RAM` peak), `512 MB` free PaaS containers OOM on audio/video inference and Hugging Face Docker Spaces now require HF PRO. **Leapcell** offers a **no-credit-card Hobby Free tier** supporting `Dockerfile` deployments up to `4 GB RAM` & `10 GB` image size:
1. Push your repository to GitHub (`git push origin main`).
2. Sign in with GitHub at **`https://leapcell.io`** → **Create Service** → select **`Sonali-CU/VeriSight-AI`**.
3. Choose **Dockerfile** deployment (`Serving Port: 8080`, `Memory: 2048 MB` or `4096 MB`, read-only rootfs safe via `/tmp/verisight_uploads` and `/kaithhealth`).
4. Once built, Leapcell assigns a permanent public HTTPS URL (`https://<service>.leapcell.app`) without requiring your laptop to stay running.

*(Note: Alternatively, Hugging Face PRO accounts can deploy via `python deploy_hf_space.py` with `PORT=7860`.)*

---

## Project Deliverables
- **40-Page Capstone Report (`.docx`):** [docs/VeriSight_AI_Project_Report_40Pages.docx](docs/VeriSight_AI_Project_Report_40Pages.docx)
- **Presentation Slides (`.pptx`):** [docs/VeriSight_AI_Presentation.pptx](docs/VeriSight_AI_Presentation.pptx)
- **10-Minute Speaker & Demo Script (`.md`):** [docs/VeriSight_AI_Presentation_Script.md](docs/VeriSight_AI_Presentation_Script.md)

---

## Ethical AI Governance
VeriSight AI is engineered strictly as a **human-in-the-loop forensic decision-support system**. Classifications (`AUTHENTIC_REAL`, `FACIAL_DEEPFAKE`, `AI_GENERATED`, `INCONCLUSIVE`) carry calibrated probability bounds (`[0.44, 0.56]` deferral safety buffer), complete dual-sided evidence, and `SHA-256` custody digests without transmitting user media to third-party servers.
