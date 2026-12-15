# VeriSight AI (v2.3) — 7-Slide Defense Presentation & Speaker Script

**Student Investigator:** Sonali Gupta (Register No.: `CU23BCA0060A`)  
**Project Supervisor:** Dr. Bharath Setturu · School of Engineering, Chanakya University  
**Slide Deck:** `docs/VeriSight_AI_7Slide_Presentation.pptx` (7 Slides · Includes Embedded Speaker Notes)  
**Total Target Presentation Time:** ~7.5 – 8.5 Minutes (+ Live Demo)

---

## Slide 1: Title, Identity & Command Center Dashboard
- **Target Pacing:** 0:00 – 1:00 (~60 sec)
- **Visual Shown on Slide:** `01_dashboard_globe.png + Chanakya University Emblem`
- **Presenter Stage Cue:** Point to the 3D Holographic Globe and the four modality benchmark cards on the Dashboard screenshot.

### Word-for-Word Script

Good morning/afternoon respected panel and Dr. Bharath Setturu. I am Sonali Gupta, Register Number CU23BCA0060A, presenting my BCA capstone project: VeriSight AI v2.3 — an Explainable Multimodal Deepfake and Generative AI Detection System for Digital Forensics and Cybersecurity.

As synthetic media rapidly outpaces human perception, investigators face two challenges: generative models create photorealistic portraits and cloned voices out of thin air, and commercial cloud detectors operate as unexplainable black boxes. On the right is our live web interface running locally on CPU at http://127.0.0.1:8000. It pairs an interactive Three.js 3D holographic globe with real-time neural domain telemetry across Image, Audio, Temporal Video, and Multimodal Late Fusion — built so everything executes offline on a standard student laptop with zero privacy leaks.

---

## Slide 2: Problem Statement, Four-Class Taxonomy & System Architecture
- **Target Pacing:** 1:00 – 2:10 (~70 sec)
- **Visual Shown on Slide:** `fig_v2_system_architecture.png + 12_fastapi_swagger_docs.png`
- **Presenter Stage Cue:** Trace Tier 1 (React 3D UI) -> Tier 2 (FastAPI Threadpool Gateway) -> Tier 3 (Visual/Video/Audio Models) -> Tier 4 (Proof Synthesis).

### Word-for-Word Script

Before building v2.3, we audited prior baseline detectors and uncovered four critical failure modes: First, models trained only on FaceForensics++ face-swaps failed completely on full-scene diffusion images like GPT-Image portraits. Second, blending a trained Log-Mel CNN with an untrained Wav2Vec 2.0 projection head injected roughly 50% random noise into audio scores. Third, evaluating 1080p room videos without face cropping dropped deepfake ROC-AUC to 0.4691 — worse than guessing. And fourth, a legacy checkerboard metric returned a mathematically constant 0.1000 on every image.

To solve this rigorously, VeriSight AI introduces a clean Four-Class Taxonomy: Authentic Real, Facial Deepfake, AI-Generated, and an ethical Inconclusive zone between 0.44 and 0.56. On the right, you see our four-tier non-blocking FastAPI architecture paired with the live Swagger OpenAPI interface at /docs, using threadpool offloading and Lock-guarded lazy singletons.

---

## Slide 3: Image & Generative AI Forensics — Proof Beyond Human Eyes
- **Target Pacing:** 2:10 – 3:30 (~80 sec)
- **Visual Shown on Slide:** `02_analyze_image_real_gradcam.png + 03_analyze_image_ai_insta.png`
- **Presenter Stage Cue:** Compare the green AUTHENTIC_REAL proof card (top screenshot) directly against the violet AI_GENERATED proof card (bottom screenshot).

### Word-for-Word Script

Turning to Visual Forensics on Slide 3: instead of relying on a single classifier, we fuse a Face-ROI-cropped FaceForensics++ EfficientNet-B0 backbone with our newly trained 2,570-dimensional Dual-Scale GenAI Diffusion Classifier. It combines global 224px context, native 256px skin-pore texture crops, and 10 physical signals including a fixed 2D Hann-windowed FFT radial decay slope and 3x3 SRM sensor residuals. Crucially, we trained with in-memory JPEG Q70–94 recompression augmentation so the model never cheats on PNG-versus-JPEG format artifacts.

On 138 strictly held-out modern images, this delivers 0.9682 ROC-AUC and 91.30% accuracy with the FFT guard — achieving 100% on unseen SDXL, Midjourney v6, FLUX.1-dev, and ChatGPT scenes. Looking at the live UI screenshots: at top right, an authentic photograph scores 75.2% real with natural optical falloff (-102.8 dB). At bottom right, a hyper-realistic AI influencer portrait is caught as AI_GENERATED (57.6%) with measurable proof: an elevated high-frequency FFT ratio of 0.784 and flattened slope (-48.0 dB), accompanied by a Layer-4 Grad-CAM spatial attention heatmap.

---

## Slide 4: Supervised Acoustic Hybrid & Interactive 3D Spectrogram UI
- **Target Pacing:** 3:30 – 4:45 (~75 sec)
- **Visual Shown on Slide:** `05_analyze_audio_spoof_spectrogram.png + 06_analyze_audio_real_3d_spectrogram.png`
- **Presenter Stage Cue:** Point out the 2D Log-Mel vs 3D Frequency Mesh toggle and the CNN (45%) + Wav2Vec2 (55%) numeric breakdown cards.

### Word-for-Word Script

For Audio Forensics on Slide 4, we eliminated untrained projection noise by training a supervised MLP head over frozen 1,536-dimensional WAV2VEC2_BASE transformer embeddings on speaker- and attack-disjoint ASVspoof 2019 Logical Access data. On 390 strictly unseen eval clips spanning spoofing attacks A07 through A19, our Log-Mel CNN alone reached 0.9268 ROC-AUC, while the trained Wav2Vec 2.0 head reached 0.9611. Combining them in a 45/55 hybrid pushed unseen-attack generalization to 0.9819 ROC-AUC, 5.38% Equal Error Rate, and 93.33% accuracy — plus 100% detection across 12 unseen WaveFake neural vocoder clips.

In the live UI screenshots on the right: the top capture exposes a neural TTS voice clone at 91.7% AI-generated confidence — proving CNN spoof risk of 99.9%, Wav2Vec2 85.0%, high-band truncation above 4 kHz, and displaying its 2D Log-Mel spectrogram. Below it, genuine human speech verifies as AUTHENTIC_REAL at 96.0% inside our interactive Three.js 3D Acoustic Topography viewer.

---

## Slide 5: Face-Cropped Temporal BiLSTM & Generative Video Detection
- **Target Pacing:** 4:45 – 5:55 (~70 sec)
- **Visual Shown on Slide:** `07_analyze_video_midjourney_ai.png + 08_analyze_video_frame_timeline.png`
- **Presenter Stage Cue:** Point to the 8-frame per-index risk cards (83%–92% risk) in the bottom screenshot and the 98.3% GenAI Video Probe badge above it.

### Word-for-Word Script

Slide 5 addresses video disinformation across two paradigms: face-swap temporal manipulation and end-to-end generative AI videos. Our 16-frame Temporal Bidirectional LSTM achieved 93.75% test accuracy and 0.9844 ROC-AUC on source-disjoint FaceForensics++ videos. When evaluating Google/Jigsaw DeepfakeDetection scenes where actors sit far from the camera, automated 1.45x Haar Face-ROI cropping lifted ROC-AUC from 0.4691 to 0.7284. Simultaneously, adding a Dual-Scale GenAI temporal probe enabled 100% detection across all 7 held-out Midjourney AI videos. By replacing slow random seeking with single-pass capture.grab() stepping, CPU frame-scan time dropped over 3x from 10.65 seconds down to 3.37 seconds.

In the right screenshots, VeriSight AI distinguishes both threats cleanly in the UI: a generative Midjourney animation is flagged at 98.3% AI_GENERATED at top, while a manipulated political interview deepfake is pinpointed at 84.5% across an 8-frame temporal anomaly timeline.

---

## Slide 6: Dynamic Late Fusion & Cryptographic SHA-256 Reports
- **Target Pacing:** 5:55 – 6:55 (~60 sec)
- **Visual Shown on Slide:** `09_analyze_multimodal_fusion.png + 10_forensic_reports_audit.png`
- **Presenter Stage Cue:** Highlight the 35% / 35% / 30% fusion stream cards (top) and the Export Audit Certificate (.json) button + SHA-256 chain (bottom).

### Word-for-Word Script

Slide 6 brings all streams together through Dynamic Late Fusion. Our fusion engine weighs Visual frames at 35%, 16-frame Temporal BiLSTM dynamics at 35%, and our Audio Hybrid at 30%. Using ffprobe, if a video has no audio track, weights automatically re-normalize to 50/50 without crashing or diluting scores. Any borderline aggregate inside 0.44 to 0.56 triggers an ethical INCONCLUSIVE safety verdict to prevent false accusations.

As seen at top right, inspecting the multimodal deepfake clip reports each stream individually — Visual 86.5%, Temporal 75.8%, Acoustic 81.4% — yielding a verified 81.2% composite spoof verdict. Every inspection automatically computes an immediate 64-character SHA-256 bitstream hash logged inside the Forensic Reports tab at bottom right, where investigators can export an immutable JSON audit certificate in one click.

---

## Slide 7: Automated Testing, Honest Limitations & Conclusion
- **Target Pacing:** 6:55 – 8:00 (~65 sec)
- **Visual Shown on Slide:** `11_methodology_architecture.png + fig_v2_video_and_latency.png`
- **Presenter Stage Cue:** Conclude calmly, gesture to the live Benchmark UI/Latency chart, and offer to switch to http://127.0.0.1:8000 for live examiner testing.

### Word-for-Word Script

Finally, Slide 7 summarizes engineering rigor, honest scientific boundaries, and future direction. All API routes, preprocessors, Wav2Vec 2.0 latent shapes, Hann-FFT physics, and forensic proof cards are verified by 17 passing Pytest integration and unit tests, alongside nearly 3x CPU latency reduction — cutting full multimodal fusion from 18.11 seconds to 6.55 seconds on CPU.

In keeping with academic honesty, we document key limitations: heavy H.264/social-media compression degrades real-world video frame accuracy, our FF++ BiLSTM test subset comprises 32 videos pending Celeb-DF v2 clearance, and MediaPipe 468-point blink/lip kinematics remain an offline module to keep live scans responsive. Future work will integrate Celeb-DF v2 scaling, asynchronous multi-face blink telemetry, and cryptographic C2PA manifest parsing. Thank you — I welcome your questions and can now demonstrate the live web app.

---

## Live Examiner Q&A Preparation (Concise Answers)

1. **How does your detector avoid cheating on PNG vs JPEG images?**  
   During `train_genai_detector.py`, every training sample receives in-memory JPEG recompression augmentation (`Q=70..94`). At inference, our FFT guard requires both `linear_genai >= 0.34` AND high-frequency spectral flattening (`spectral_ratio >= 0.76`, `radial_decay_slope >= -55.0`), verified invariant when re-saving real and AI portraits at JPEG `Q85`.
2. **Why fuse a Log-Mel CNN with Wav2Vec 2.0 instead of relying on Wav2Vec 2.0 alone?**  
   On unseen `ASVspoof 2019 LA Eval` (`N=390`, `A07–A19`), Wav2Vec 2.0 reached `0.9611` AUC overall but scored `46.7%` individually on `A07/A10/A19`. Blending `45% AudioSpoofCNN + 55% Supervised Wav2Vec 2.0` compensates both blind spots cleanly, lifting combined performance to **`0.9819` ROC-AUC and `5.38%` EER (`93.33%` accuracy)**.
3. **How do you prevent test accuracy leakage across frames from the same video?**  
   FaceForensics++ uses Union-Find source-video ID clustering (`140 Train / 28 Val / 32 Test`), ASVspoof 2019 LA strictly separates speakers and attack algorithms (`A01–A06` train vs `A07–A19` unseen eval), and GenAI evaluation isolates strictly unseen cohorts (`N=138`) plus 7 held-out Midjourney MP4s.