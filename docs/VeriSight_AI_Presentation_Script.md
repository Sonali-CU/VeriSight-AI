# VeriSight AI — 10-Minute Presentation & Live Multi-Tab Demo Script

**Total Duration:** ~10 Minutes (10 Focused Slides + 4 Live Model Demos, 1 Sample Each)  
**App URL During Demo:** `http://127.0.0.1:8000` (Multi-Tab UI: `Overview` | `Image` | `Audio` | `Video` | `Fusion` | `10v10 Eval` | `How It Works`)  
**Slide Deck:** `docs/VeriSight_AI_Presentation.pptx` *(Every slide also embeds concise speaker notes.)*

---

## Pre-Presentation 20-Second Setup
1. Keep **Chrome/Edge** open to `http://127.0.0.1:8000/` on the **`Overview`** tab (green **`Engine Online`** pill active).
2. Confirm clean cache reload so all 7 top tabs render properly without sidebars or duplicate buttons.
3. Keep `docs/VeriSight_AI_Presentation.pptx` open in slide-show mode and `Alt+Tab` cleanly on Slides 5–8.

---

## Slide-by-Slide Speaking Script & Live Click Flow

### [0:00 – 0:45] Slide 1 — Opening Hook & Core Promise
> "Good morning everyone. Today a realistic AI-generated portrait, a 3-second cloned voice note, or a synthetic face-swap video can deceive human eyes and ears completely. Yet most detection systems fail trust in two ways: they cover only a single media type, or they behave like black boxes—printing a flat '90% Fake' score without proving *why*.
>
> **VeriSight AI** solves both problems on a local workstation. Across dedicated labs for **Image, Voice, Video, and Audio-Visual Fusion**, VeriSight inspects technical evidence supporting **both Authenticity and Manipulation side by side**, and then explains its verdict in clear, everyday language backed by measurable proof."

---

### [0:45 – 1:35] Slide 2 — Problem Statement & Core Innovation
> "Traditional detectors struggle for three practical reasons: first, unimodal tools miss hybrid deception—like cloning a fake voice onto a real video clip; second, one-sided alerts invite blind guesses; and third, sending private evidence to third-party servers compromises privacy.
>
> VeriSight fixes this with three core pillars: balanced **Dual Real + Fake evidence** displayed first, an automated **Plain-English Conclusion** pointing directly to the measured signals, and a safety guardrail between **44% and 56%** that returns **INCONCLUSIVE** instead of risking false accusations. All verification stays **100% local**, sealed immediately with a **SHA-256** digest."

---

### [1:35 – 2:25] Slide 3 — End-to-End 4-Stage Architecture
> "Here is the complete 4-stage flow powering VeriSight:
> 1. **Local Ingest:** Every file receives a cryptographic SHA-256 checksum on entry.
> 2. **Dual-Domain Extraction:** Visual models analyze spatial face seams alongside 2D Fast Fourier camera physics; acoustic models inspect spectral harmonics and millisecond voice transitions; temporal video tracks 16 sequential frames.
> 3. **Dynamic Late Fusion:** Audio-visual inputs are blended dynamically (`35% Visual / 35% Temporal / 30% Audio`)—and automatically adapt to `50% / 50%` if a silent clip is uploaded.
> 4. **Dual-Proof Explanation:** Findings are organized into green Authentic proof, magenta Manipulation proof, and an everyday human explanation."

---

### [2:25 – 3:05] Slide 4 — Multi-Tab Forensic Workbench Overview
*(Point to live Overview capture on Slide 4 or switch briefly to Browser `Overview` tab)*
> "Our web interface keeps every forensic discipline clean and focused inside its own dedicated tab—**Image, Audio, Video, and Fusion**—alongside the interactive 3D Threat Globe on **Overview**, a held-out **10v10 Eval** matrix, and **How It Works**. Notice how once you open a tab and run an analysis, the verdict, dual Real/Fake proof, and visualizations span the full screen cleanly so nothing feels cramped.
>
> Now let's test **all four AI models live**, demonstrating **one concrete sample** on each tab."

---

### [3:05 – 4:30] Slide 5 — Live Model Demo 1/4: Image Forensics
**[SWITCH TO BROWSER → Click `Image` Tab → Click `GenAI Render` (`07_ChatGPT_AI_Render.png`)]**
> "First, our **Image model** evaluates facial manipulation boundaries alongside whole-scene generative texture and 2D lens light-decay physics.
>
> *(Click `GenAI Render` and wait ~1 second)*  
> Notice the full-width result: VeriSight classifies this diffusion image as **SPOOF-LIKE (`AI_GENERATED`)** with **86.5% confidence**. Look at the dual proof cards first:
> - On the **green Real side**, VeriSight fairly reports that periodic checkerboard artifacts stayed low (`0.020`) and some smooth facial regions fit (`18.8%`)—showing *why* it looks convincing to the naked eye.
> - On the **magenta Fake side**, high-frequency spectral excess jumps to **`0.814`** (above the `0.72` real camera boundary), radial light decay flattens to **`-41.8 dB/dec`**, and generative synthesis risk scores **`86.5%`**.
> - Scrolling directly below, **Plain English** summarizes that exact spectral flatness, and **Grad-CAM** highlights where the network focused."

---

### [4:30 – 5:55] Slide 6 — Live Model Demo 2/4: Voice & Audio Anti-Spoofing
**[CLICK `Audio` Tab → Click `Cloned Voice` (`03_AI_Synthesized_Spoof_Voice.flac`) → Toggle `3D Frequency Mesh`]**
> "Second, human ears struggle to catch fluent voice clones. Our **Audio model** fuses a `64-band Log-Mel` spectrogram detector (`45%`) with a `Wav2Vec 2.0` speech-transition model (`55%`).
>
> *(Click `Cloned Voice`)*  
> VeriSight classifies this sample as **SPOOF-LIKE (`AI_GENERATED Speech`)** with **91.7% confidence**.
> - On the **green Real side**, fluent rhythm retains a `15.0%` fit around `1646 Hz`.
> - On the **magenta Fake side**, the spectrogram probe spikes to **`99.9%`**, speech-frame smoothness reaches **`85.0%` (`0.825`)**, and energy above `4 kHz` drops to **`10.1%`**—exposing typical neural vocoder high-band cutoffs.
> - *(Click `3D Frequency Mesh`)* And toggling our interactive **3D Acoustic Topography** lets an investigator visually examine those high-frequency dropouts directly."

---

### [5:55 – 7:10] Slide 7 — Live Model Demo 3/4: Temporal Video Forensics
**[CLICK `Video` Tab → Click `Deepfake Swap` (`06_Multimodal_Video_Sample.mp4`)]**
> "Third, modern manipulated videos can look fine on individual screenshots yet flicker subtly over time. Our **Video model** examines 16 consecutive timestamps using a face-cropped `BiLSTM` paired with keyframe generative probing.
>
> *(Click `Deepfake Swap`)*  
> Here the verdict hits **SPOOF-LIKE (`AI_GENERATED`)** at **75.8% confidence**. Notice the insight in our Dual Proof cards:
> - On the **green Real side**, consecutive lighting coherence measures **`0.995`**, proving why smooth lighting deceives human viewers during playback.
> - On the **magenta Fake side**, sequential boundary drift hits **`73.9%`** and keyframe diffusion synthesis measures **`75.8%`**—catching manipulation inside individual frames alongside synchronized playback below."

---

### [7:10 – 8:25] Slide 8 — Live Model Demo 4/4: Multimodal Audio-Visual Fusion
**[CLICK `Fusion` Tab → Click `Manipulated AV Clip` (`06_Multimodal_Video_Sample.mp4`)]**
> "Fourth, attackers often dub a cloned voice onto authentic human camera video, fooling visual-only detectors. Our **Multimodal Fusion** tab checks **Visual (`35%`), Temporal (`35%`), and Acoustic (`30%`)** streams together—and automatically rebalances to `50% / 50%` if a silent clip is supplied.
>
> *(Click `Manipulated AV Clip`)*  
> Notice how all three streams corroborate deception here: **Visual `86.5%`**, **Temporal `75.8%`**, and **Acoustic `81.4%`**, producing an **81.2% combined confidence verdict** plus a ready-to-export **SHA-256 Chain-of-Custody JSON receipt** at the bottom."

---

### [8:25 – 9:15] Slide 9 — Empirical Benchmarks (`80` Held-Out Clips · `10R / 10F` Each)
**[SWITCH BACK TO SLIDES → Slide 9 *(or flash `10v10 Eval` tab for 10 seconds)*]**
> "To verify performance without training-set leakage, we evaluated **80 strictly held-out clips**—10 Real and 10 Fake across every single modality:
> - **Image:** **`95.0%` Accuracy** and **`0.98` ROC-AUC** (and `0.968` AUC across unseen diffusion generators).
> - **Audio:** **`85.0%` Accuracy** and **`0.94` ROC-AUC** (`0.982` AUC across 390 unseen ASVspoof vocoders).
> - **Multimodal Rescue:** Notice **Video-Only** drops to **`60.0%` accuracy (`0.71` AUC)** when heavy compression softens pixel textures (6 false positives). When **Multimodal Fusion** blends audio and temporal motion together, false positives plunge from 6 to 2—lifting accuracy **+20% to `80.0%` (`0.93` ROC-AUC)**."

---

### [9:15 – 10:00] Slide 10 — Strengths, Limitations, Roadmap & Closing
> "In summary, VeriSight AI delivers four complementary forensic detectors inside a clean, privacy-first multi-tab workbench—replacing opaque single scores with balanced **Real vs. Fake** evidence and everyday human reasoning.
>
> We are equally transparent about boundaries: extreme low-bitrate video compression challenges single-stream visual frames (mitigated cleanly by audio-visual fusion), and ambiguous files (`44%–56%`) intentionally defer to human review as **INCONCLUSIVE**. Going forward, expanding compression-resilient video training and integrating hardware **C2PA provenance manifests** will extend reliability even further.
>
> Thank you—I would be glad to take any questions or inspect additional samples live!"

---

## Quick Q&A Cheat Sheet
- **Why show both Real AND Fake evidence even on obvious deepfakes?**  
  Showing authentic cues builds scientific credibility: judges see *why* the media looked convincing to humans (e.g., `0.995` lighting continuity or `0.020` low grid noise) alongside exact physical/neural proofs of manipulation.
- **How does Fusion handle a manipulated video with no sound track?**  
  Media probing detects zero audio tracks cleanly and re-normalizes `Visual 50% + Temporal 50%` so missing sound never dilutes the risk score.
- **Where are the technical model descriptions located?**  
  Static workbench tabs stay clean and signal-focused for investigators, while the dedicated **`How It Works`** tab dynamically loads architectural specifications from the backend.
