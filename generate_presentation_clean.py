"""
Builds a focused, presentation-ready 10-slide capstone & product demo deck
for VeriSight AI, featuring the Multi-Tab UI and 1 live sample demo per model
(Image, Audio, Video, Multimodal Fusion), plus structured speaker notes.
"""

from pathlib import Path
from PIL import Image
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN

PROJECT_ROOT = Path(r"c:\Users\DELL\Desktop\VeriSight_AI_v2_FastAPI_Starter\VeriSight_AI_v2")
FIG_DIR = PROJECT_ROOT / "docs" / "figures"
SS_DIR = PROJECT_ROOT / "docs" / "screenshots"
OUT_PPT = PROJECT_ROOT / "docs" / "VeriSight_AI_Presentation.pptx"


def build_presentation():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # Obsidian Forensic Palette
    BG = RGBColor(7, 11, 23)
    CARD = RGBColor(15, 22, 42)
    CARD_DEEP = RGBColor(10, 16, 32)
    BORDER = RGBColor(42, 66, 110)
    CYAN = RGBColor(56, 189, 248)
    EMERALD = RGBColor(16, 185, 129)
    MAGENTA = RGBColor(236, 72, 153)
    VIOLET = RGBColor(167, 139, 250)
    AMBER = RGBColor(245, 158, 11)
    WHITE = RGBColor(248, 250, 252)
    MUTED = RGBColor(180, 194, 212)

    def paint_bg(slide):
        r = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
        r.fill.solid()
        r.fill.fore_color.rgb = BG
        r.line.fill.background()

    def add_header(slide, kicker, title, slide_no, time_slot):
        kb = slide.shapes.add_textbox(Inches(0.6), Inches(0.22), Inches(9.5), Inches(0.28))
        kp = kb.text_frame.paragraphs[0]
        kp.text = kicker.upper()
        kp.font.name = "Arial"
        kp.font.size = Pt(10)
        kp.font.bold = True
        kp.font.color.rgb = CYAN

        tb = slide.shapes.add_textbox(Inches(0.6), Inches(0.48), Inches(9.8), Inches(0.50))
        tp = tb.text_frame.paragraphs[0]
        tp.text = title
        tp.font.name = "Arial"
        tp.font.size = Pt(21)
        tp.font.bold = True
        tp.font.color.rgb = WHITE

        badge = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE, Inches(10.65), Inches(0.30), Inches(2.08), Inches(0.40)
        )
        badge.adjustments[0] = 0.25
        badge.fill.solid()
        badge.fill.fore_color.rgb = CARD
        badge.line.color.rgb = CYAN
        badge.line.width = Pt(1.0)
        bp = badge.text_frame.paragraphs[0]
        bp.alignment = PP_ALIGN.CENTER
        bp.text = f"Slide {slide_no}/10 · {time_slot}"
        bp.font.name = "Arial"
        bp.font.size = Pt(9.5)
        bp.font.bold = True
        bp.font.color.rgb = CYAN

    def add_card(slide, left, top, width, height, title=None, title_color=CYAN, fill=CARD, border=BORDER):
        c = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
        c.adjustments[0] = 0.03
        c.fill.solid()
        c.fill.fore_color.rgb = fill
        c.line.color.rgb = border
        c.line.width = Pt(1.1)
        if title:
            tb = slide.shapes.add_textbox(
                left + Inches(0.18), top + Inches(0.11), width - Inches(0.36), Inches(0.30)
            )
            p = tb.text_frame.paragraphs[0]
            p.text = title
            p.font.name = "Arial"
            p.font.size = Pt(11.2)
            p.font.bold = True
            p.font.color.rgb = title_color
        return c

    def add_bullets(slide, left, top, width, height, lines, size=11, color=WHITE, gap=6):
        tb = slide.shapes.add_textbox(left, top, width, height)
        tf = tb.text_frame
        tf.word_wrap = True
        for i, line in enumerate(lines):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.text = (
                line
                if line.startswith(("•", "1.", "2.", "3.", "4.", "REAL:", "FAKE:", "CONCLUSION:", "DEMO:", "MODEL:"))
                else f"• {line}"
            )
            p.font.name = "Arial"
            p.font.size = Pt(size)
            p.font.color.rgb = color
            p.space_after = Pt(gap)

    def add_pic_fit(slide, img_path: Path, left, top, max_w, max_h):
        if not img_path.is_file():
            raise FileNotFoundError(f"Required screenshot/figure missing: {img_path}")
        with Image.open(img_path) as im:
            iw, ih = im.size
        aspect = iw / ih
        box_aspect = max_w / max_h
        if aspect >= box_aspect:
            w = max_w
            h = max_w / aspect
        else:
            h = max_h
            w = max_h * aspect
        dx = (max_w - w) / 2
        dy = (max_h - h) / 2
        slide.shapes.add_picture(str(img_path), left + dx, top + dy, w, h)

    def set_notes(slide, txt):
        slide.notes_slide.notes_text_frame.text = txt.strip()

    # =========================================================================
    # SLIDE 1: TITLE & VALUE PROPOSITION
    # =========================================================================
    s1 = prs.slides.add_slide(blank)
    paint_bg(s1)
    add_card(s1, Inches(0.75), Inches(0.85), Inches(11.83), Inches(3.25), border=CYAN)
    tb = s1.shapes.add_textbox(Inches(1.15), Inches(1.18), Inches(11.0), Inches(2.65))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "MULTIMODAL SYNTHETIC MEDIA FORENSICS  ·  CHANAKYA UNIVERSITY CAPSTONE"
    p.font.name = "Arial"
    p.font.size = Pt(11.5)
    p.font.bold = True
    p.font.color.rgb = CYAN

    p2 = tf.add_paragraph()
    p2.text = "VeriSight AI: See Beyond the Fake"
    p2.font.name = "Arial"
    p2.font.size = Pt(38)
    p2.font.bold = True
    p2.font.color.rgb = WHITE
    p2.space_before = Pt(10)

    p3 = tf.add_paragraph()
    p3.text = (
        "Explainable Local Detection Across Images, Voice, Video & Audio-Visual Fusion\n"
        "Showing Both Authentic & Synthetic Evidence First — Followed by Plain-English Conclusions"
    )
    p3.font.name = "Arial"
    p3.font.size = Pt(15)
    p3.font.color.rgb = MUTED
    p3.space_before = Pt(12)

    pillars = [
        ("4 DEDICATED MODELS", "Image, Voice/Audio, Temporal Video & Audio-Visual Fusion", CYAN),
        ("DUAL EVIDENCE PROOF", "Measures Authentic + Fake signals side by side before concluding", EMERALD),
        ("PLAIN-ENGLISH AUDIT", "Translates optical physics & neural scores for non-technical users", VIOLET),
        ("100% LOCAL PRIVACY", "Zero third-party uploads · SHA-256 chain-of-custody seals", AMBER),
    ]
    for i, (t, d, col) in enumerate(pillars):
        x = Inches(0.75 + i * 3.01)
        add_card(s1, x, Inches(4.45), Inches(2.80), Inches(1.85), t, col)
        add_bullets(s1, x + Inches(0.18), Inches(5.00), Inches(2.44), Inches(1.15), [d], size=11.5, color=MUTED)

    ft = s1.shapes.add_textbox(Inches(0.8), Inches(6.62), Inches(11.7), Inches(0.38))
    fp = ft.text_frame.paragraphs[0]
    fp.text = "Presented by: Sonali Gupta (CU23BCA0060A)  |  Supervisor: Dr. Bharath Setturu"
    fp.font.name = "Arial"
    fp.font.size = Pt(11)
    fp.font.color.rgb = CYAN

    set_notes(s1, """[0:00 - 0:45] SLIDE 1 - OPENING HOOK
"Good morning everyone. Today a realistic AI portrait, a 3-second cloned voice clip, or a dubbed video can deceive human eyes and ears completely. Yet most existing tools behave like opaque black boxes: they scan only one media type and print a cold '90% Fake' score without proving WHY.

VeriSight AI solves both trust gaps on a single local workstation. Across dedicated labs for Image, Voice, Video, and combined Audio-Visual Fusion, VeriSight weighs technical evidence supporting BOTH Authenticity and Manipulation side by side—and then explains its verdict in clear, everyday language backed by concrete visual and acoustic proof." """)

    # =========================================================================
    # SLIDE 2: PROBLEM STATEMENT & CORE INNOVATIONS
    # =========================================================================
    s2 = prs.slides.add_slide(blank)
    paint_bg(s2)
    add_header(s2, "Problem Statement & Core Solution", "Why Standard Black-Box Detectors Fail Real Forensics", 2, "0:45 - 1:35")

    cards2 = [
        ("THE THREAT LANDSCAPE", MAGENTA, [
            "Modern attacks span two fronts: facial manipulation (face-swaps, expression reenactment) and full generative synthesis (diffusion portraits, AI video, cloned voices).",
            "Unimodal detectors miss hybrid deception—such as cloning an AI voice over genuine camera footage.",
            "Aggressive video compression destroys pixel detail and triggers false alarms on authentic clips."
        ]),
        ("VERISIGHT'S DUAL-PROOF ANSWER", EMERALD, [
            "Balanced Transparency: Every scan displays green Authentic cues on the left and magenta Manipulation cues on the right.",
            "Human Accountability: A Plain-English Decision Box links exact measurements directly to the final category (Real, Deepfake, AI-Generated, or Inconclusive).",
            "Safety Margin: Scores in [44%, 56%] defer to INCONCLUSIVE instead of risking wrongful accusations."
        ]),
        ("PRIVACY & CUSTODY DESIGN", CYAN, [
            "Runs locally on commodity CPU without sending sensitive media to external cloud APIs.",
            "Every upload receives an immediate SHA-256 bitstream hash and exportable JSON audit dossier.",
            "Clean multi-tab interface separates each forensic discipline with full-width proof visibility."
        ]),
    ]
    for i, (t, col, items) in enumerate(cards2):
        x = Inches(0.6 + i * 4.10)
        add_card(s2, x, Inches(1.26), Inches(3.92), Inches(5.72), t, col)
        add_bullets(s2, x + Inches(0.20), Inches(1.78), Inches(3.52), Inches(4.95), items, size=11.5, color=MUTED, gap=11)

    set_notes(s2, """[0:45 - 1:35] SLIDE 2 - PROBLEM & CORE INNOVATIONS
"Traditional detectors fail investigators for three reasons: first, they test only one medium; second, they give one-sided suspicious scores without showing any authentic counter-evidence; and third, uploading private footage to remote servers breaks confidentiality.

VeriSight changes the workflow completely. Every prediction weighs authentic camera physics and natural voice dynamics alongside synthetic anomalies, places borderline files between 44% and 56% into an explicit Inconclusive review zone, and computes a local SHA-256 custody seal without touching the cloud." """)

    # =========================================================================
    # SLIDE 3: CLEAN END-TO-END SYSTEM ARCHITECTURE (NATIVE VECTOR DIAGRAM)
    # =========================================================================
    s3 = prs.slides.add_slide(blank)
    paint_bg(s3)
    add_header(s3, "System Architecture", "Four-Stage Multimodal Detection & Dual-Proof Pipeline", 3, "1:35 - 2:25")

    # Stage 1 (Top Banner)
    add_card(
        s3,
        Inches(0.6),
        Inches(1.24),
        Inches(12.13),
        Inches(0.95),
        "STAGE 1 · MULTI-TAB CLIENT INGEST & CRYPTOGRAPHIC SHA-256 SEAL",
        CYAN,
        fill=CARD_DEEP,
        border=CYAN,
    )
    add_bullets(
        s3,
        Inches(0.78),
        Inches(1.66),
        Inches(11.75),
        Inches(0.45),
        [
            "Dedicated Image, Audio, Video, and Fusion tabs hash media locally with SHA-256 and standardize pixel/audio inputs before routing."
        ],
        size=11,
        color=WHITE,
    )

    # Stage 2 (4 Specialist Engines)
    specs = [
        ("IMAGE ENGINE", CYAN, [
            "Face-ROI EfficientNet-B0",
            "2570-d GenAI Texture Classifier",
            "2D Hann-FFT 1/f Optics + SRM",
            "Grad-CAM Saliency Map"
        ]),
        ("VOICE / AUDIO ENGINE", VIOLET, [
            "45% 64-Band Log-Mel 2D-CNN",
            "55% Wav2Vec 2.0 Speech Head",
            "Spectral Cutoff (>4 kHz Check)",
            "Interactive 2D / 3D Topography"
        ]),
        ("TEMPORAL VIDEO ENGINE", MAGENTA, [
            "16-Frame Face-ROI BiLSTM",
            "Keyframe Diffusion Texture Probe",
            "Consecutive Transition Coherence",
            "Eye-Blink & Motion Kinematics"
        ]),
        ("MULTIMODAL FUSION", EMERALD, [
            "35% Visual · 35% Temp · 30% Audio",
            "Auto-Adapts 50/50 on Silent Clips",
            "Uncertainty Margin [44%, 56%]",
            "Catches Voice Dubs on Real Video"
        ]),
    ]
    for i, (st, col, items) in enumerate(specs):
        x = Inches(0.6 + i * 3.08)
        add_card(s3, x, Inches(2.44), Inches(2.90), Inches(2.22), st, col)
        add_bullets(s3, x + Inches(0.16), Inches(2.92), Inches(2.58), Inches(1.65), items, size=10.3, color=MUTED, gap=5)

    # Stage 3 (Parallel Dual Proof Boxes)
    add_card(
        s3,
        Inches(0.6),
        Inches(4.88),
        Inches(5.92),
        Inches(1.12),
        "STAGE 3A · AUTHENTIC / REAL EVIDENCE BUILDER",
        EMERALD,
        border=EMERALD,
    )
    add_bullets(
        s3,
        Inches(0.78),
        Inches(5.30),
        Inches(5.55),
        Inches(0.65),
        ["Collects natural 1/f camera optics, camera sensor noise, organic vocal cadence & smooth lighting coherence."],
        size=10.5,
        color=WHITE,
    )

    add_card(
        s3,
        Inches(6.81),
        Inches(4.88),
        Inches(5.92),
        Inches(1.12),
        "STAGE 3B · SYNTHETIC / FAKE EVIDENCE BUILDER",
        MAGENTA,
        border=MAGENTA,
    )
    add_bullets(
        s3,
        Inches(6.99),
        Inches(5.30),
        Inches(5.55),
        Inches(0.65),
        ["Isolates upsampling excess (>0.72), neural vocoder bandwidth drops, face-swap warp flicker & temporal drift."],
        size=10.5,
        color=WHITE,
    )

    # Stage 4 (Bottom Verdict + Plain English Strip)
    add_card(
        s3,
        Inches(0.6),
        Inches(6.18),
        Inches(12.13),
        Inches(0.88),
        "STAGE 4 · CALIBRATED VERDICT, PLAIN-ENGLISH CONCLUSION & JSON CUSTODY AUDIT",
        VIOLET,
        fill=CARD_DEEP,
        border=VIOLET,
    )
    add_bullets(
        s3,
        Inches(0.78),
        Inches(6.58),
        Inches(11.75),
        Inches(0.42),
        [
            "Synthesizes Real vs. Fake cues into AUTHENTIC_REAL / FACIAL_DEEPFAKE / AI_GENERATED / INCONCLUSIVE + everyday explanation & receipt."
        ],
        size=10.8,
        color=WHITE,
    )

    set_notes(s3, """[1:35 - 2:25] SLIDE 3 - ARCHITECTURE
"This four-stage pipeline powers every analysis in VeriSight AI:
First, our Multi-Tab local interface hashes media with SHA-256 and routes it to the chosen channel.
Second, four specialist engines extract domain-specific features—spatial texture and FFT optics for images, 45/55 Log-Mel plus Wav2Vec 2.0 acoustics for audio, 16-frame face motion sequences for video, and dynamic 35/35/30 fusion across sight, motion, and sound.
Third, VeriSight deliberately constructs both Real Evidence and Fake Evidence lists in parallel.
Fourth, everything culminates in a calibrated verdict, a clear Plain-English explanation citing exact numbers, and an exportable JSON custody certificate." """)

    # =========================================================================
    # SLIDE 4: MULTI-TAB USER INTERFACE OVERVIEW
    # =========================================================================
    s4 = prs.slides.add_slide(blank)
    paint_bg(s4)
    add_header(s4, "Interactive Application", "Clean Multi-Tab Workbench with Dedicated Modality Labs", 4, "2:25 - 3:05")

    add_card(s4, Inches(0.6), Inches(1.24), Inches(8.75), Inches(5.78), "LIVE MULTI-TAB OVERVIEW (3D SENSOR MATRIX + DEDICATED LAB TABS)", CYAN)
    add_pic_fit(s4, SS_DIR / "v24_overview.png", Inches(0.75), Inches(1.66), Inches(8.45), Inches(5.22))

    add_card(s4, Inches(9.55), Inches(1.24), Inches(3.18), Inches(5.78), "WORKFLOW ADVANTAGES", VIOLET)
    add_bullets(s4, Inches(9.73), Inches(1.76), Inches(2.82), Inches(5.00), [
        "Dedicated Tabs: Separate Image, Audio, Video, Fusion, 10v10 Eval, and How It Works labs.",
        "Full-Width Proof Canvas: Zero cramped sidebars—Dual Evidence, Grad-CAM, 3D spectrograms, and timelines expand across the full screen.",
        "3D Threat Globe: Interactive orbital sensor nodes route directly into any forensic discipline.",
        "Model-Agnostic Clarity: Investigators focus cleanly on verifiable evidence rather than technical jargon."
    ], size=11, color=MUTED, gap=10)

    set_notes(s4, """[2:25 - 3:05] SLIDE 4 - MULTI-TAB WORKBENCH
"We engineered a clean multi-tab workspace so investigators never deal with cramped sidebars or repetitive buttons. Each detection channel—Image, Audio, Video, and Fusion—has its own full-width tab, supported by our interactive 3D Overview globe and a held-out 10-Real vs 10-Fake Evaluation explorer.

Now let's switch to our live browser and walk through all four AI models step by step, demonstrating one sample per model." """)

    # =========================================================================
    # SLIDE 5: MODEL 1 + DEMO (IMAGE FORENSICS — 1 SAMPLE, 2x LARGER SCREENS)
    # =========================================================================
    s5 = prs.slides.add_slide(blank)
    paint_bg(s5)
    add_header(s5, "Model Demo 1 / 4  ·  Image Forensics", "Dual-Domain Image Model + Live Sample: GenAI Render (86.5% AI)", 5, "3:05 - 4:30")

    add_card(s5, Inches(0.6), Inches(1.18), Inches(5.85), Inches(1.88), "IMAGE MODEL & LIVE SAMPLE SELECTED", CYAN)
    add_bullets(s5, Inches(0.78), Inches(1.58), Inches(5.50), Inches(1.40), [
        "MODEL: Face-ROI EfficientNet-B0 + 2570-d GenAI Texture Classifier + 2D Hann-FFT lens physics & SRM camera residuals.",
        "DEMO: 'GenAI Render' (07_ChatGPT_AI_Render.png) -> Verdict: SPOOF-LIKE (AI_GENERATED · 86.5% Confidence)."
    ], size=10.4, color=WHITE, gap=6)

    add_card(s5, Inches(6.65), Inches(1.18), Inches(6.08), Inches(1.88), "MEASURED DUAL PROOF -> CONCLUSION", MAGENTA, border=MAGENTA)
    add_bullets(s5, Inches(6.83), Inches(1.58), Inches(5.72), Inches(1.40), [
        "REAL: Low checkerboard excess (0.020) and 18.8% partial facial smoothness.",
        "FAKE: High-freq FFT excess ratio 0.814 (> 0.72 bound), flattened -41.8 dB slope & 86.5% diffusion synthesis risk.",
        "CONCLUSION: Plain English flags spectral flatness rather than cut-and-paste edges, confirmed by Grad-CAM."
    ], size=10.1, color=WHITE, gap=4)

    add_card(s5, Inches(0.6), Inches(3.20), Inches(5.96), Inches(3.88), "LIVE IMAGE TAB · VERDICT + REAL VS FAKE PROOF", EMERALD)
    add_pic_fit(s5, SS_DIR / "v24_image_banner_proof.png", Inches(0.72), Inches(3.60), Inches(5.72), Inches(3.36))

    add_card(s5, Inches(6.77), Inches(3.20), Inches(5.96), Inches(3.88), "PLAIN-ENGLISH AUDIT + GRAD-CAM HEATMAP + FFT STRIP", VIOLET)
    add_pic_fit(s5, SS_DIR / "v24_image_gradcam.png", Inches(6.89), Inches(3.60), Inches(5.72), Inches(3.36))

    set_notes(s5, """[3:05 - 4:30] SLIDE 5 - LIVE DEMO 1: IMAGE TAB (CLICK 'IMAGE' -> CLICK 'GENAI RENDER')
[LIVE BROWSER ACTION: Click 'Image' tab -> click 'GenAI Render' -> show full-width proof & scroll to Grad-CAM:]
"First, our Image model combines facial boundary inspection with global diffusion texture analysis and 2D Fast Fourier lens physics. Real camera lenses attenuate light cleanly, whereas AI generators leave high-frequency spectral excess.

Let's test one live sample: 'GenAI Render' (07_ChatGPT_AI_Render.png). Within a second, VeriSight outputs SPOOF-LIKE (AI_GENERATED) at 86.5% confidence. On the green Real card, it notes low grid index (0.020) and 18.8% natural texture fit. On the magenta Fake card, the high-frequency FFT ratio climbs to 0.814—above the 0.72 camera limit—and radial decay flattens to -41.8 dB. Below, Plain English explains how spectral flatness proves AI generation, alongside a Grad-CAM focus map." """)

    # =========================================================================
    # SLIDE 6: MODEL 2 + DEMO (AUDIO ANTI-SPOOFING — 1 SAMPLE, 2x LARGER SCREENS)
    # =========================================================================
    s6 = prs.slides.add_slide(blank)
    paint_bg(s6)
    add_header(s6, "Model Demo 2 / 4  ·  Audio & Voice Forensics", "Hybrid Acoustic Ensemble + Live Sample: Cloned Voice (91.7% AI)", 6, "4:30 - 5:55")

    add_card(s6, Inches(0.6), Inches(1.18), Inches(5.85), Inches(1.88), "ACOUSTIC HYBRID & LIVE SAMPLE SELECTED", VIOLET)
    add_bullets(s6, Inches(0.78), Inches(1.58), Inches(5.50), Inches(1.40), [
        "MODEL: Calibrated 45% 64-band Log-Mel 2D-CNN (harmonics) + 55% Wav2Vec 2.0 projection head (speech transitions).",
        "DEMO: 'Cloned Voice' (03_AI_Synthesized_Spoof_Voice.flac) -> Verdict: SPOOF-LIKE (AI_GENERATED · 91.7% Confidence)."
    ], size=10.4, color=WHITE, gap=6)

    add_card(s6, Inches(6.65), Inches(1.18), Inches(6.08), Inches(1.88), "MEASURED DUAL PROOF -> CONCLUSION", CYAN, border=MAGENTA)
    add_bullets(s6, Inches(6.83), Inches(1.58), Inches(5.72), Inches(1.40), [
        "REAL: Fluent pitch flow retains 15.0% natural cadence fit around 1646 Hz centroid.",
        "FAKE: 99.9% Log-Mel vocoder artifact risk, 85.0% latent smoothness anomaly (0.825), and 10.1% energy above 4 kHz.",
        "CONCLUSION: Plain English exposes high-frequency vocoder drop-off despite human-sounding flow + 3D acoustic mesh."
    ], size=10.1, color=WHITE, gap=4)

    add_card(s6, Inches(0.6), Inches(3.20), Inches(5.96), Inches(3.88), "LIVE AUDIO TAB · VERDICT + REAL VS FAKE PROOF", CYAN)
    add_pic_fit(s6, SS_DIR / "v24_audio_banner_proof.png", Inches(0.72), Inches(3.60), Inches(5.72), Inches(3.36))

    add_card(s6, Inches(6.77), Inches(3.20), Inches(5.96), Inches(3.88), "PLAIN-ENGLISH AUDIT + INTERACTIVE 3D SPECTROGRAM", EMERALD)
    add_pic_fit(s6, SS_DIR / "v24_audio_3d_proof.png", Inches(6.89), Inches(3.60), Inches(5.72), Inches(3.36))

    set_notes(s6, """[4:30 - 5:55] SLIDE 6 - LIVE DEMO 2: AUDIO TAB (CLICK 'AUDIO' -> CLICK 'CLONED VOICE' -> TOGGLE '3D FREQUENCY MESH')
[LIVE BROWSER ACTION: Click 'Audio' tab -> click 'Cloned Voice' -> scroll and toggle '3D Frequency Mesh':]
"Second, fluent cloned voices easily fool human listeners. Our Audio model combines 45% 64-band Log-Mel spectral analysis with 55% Wav2Vec 2.0 frame transitions.

Running our sample 'Cloned Voice' live, VeriSight detects SPOOF-LIKE (AI_GENERATED Speech) at 91.7% confidence. In green, it acknowledges 15.0% smooth pitch cadence; in magenta, Log-Mel hits 99.9% vocoder risk, latent smoothness hits 85.0% (0.825), and high-frequency speech energy above 4 kHz drops to 10.1%. Toggling the 3D Frequency Mesh visualizes those spectral anomalies interactively." """)

    # =========================================================================
    # SLIDE 7: MODEL 3 + DEMO (TEMPORAL VIDEO — 1 SAMPLE)
    # =========================================================================
    s7 = prs.slides.add_slide(blank)
    paint_bg(s7)
    add_header(s7, "Model Demo 3 / 4  ·  Video Sequence Forensics", "Temporal BiLSTM + Keyframe Probe · Sample: Deepfake Swap (75.8%)", 7, "5:55 - 7:10")

    add_card(s7, Inches(0.6), Inches(1.24), Inches(4.45), Inches(5.78), "VIDEO MODEL & SAMPLE PROOF", MAGENTA, border=MAGENTA)
    add_bullets(s7, Inches(0.78), Inches(1.74), Inches(4.08), Inches(5.05), [
        "MODEL: Face-cropped 16-frame Bidirectional LSTM tracks subtle identity flicker alongside keyframe diffusion probing & blink dynamics.",
        "DEMO: 'Deepfake Swap' (06_Multimodal_Video_Sample.mp4) -> Verdict: AI_GENERATED (75.8% Confidence).",
        "REAL: Smooth 0.995 inter-frame lighting coherence (showing why modern synthetic clips look seamless to eyes).",
        "FAKE: 73.9% sequential boundary manipulation risk & 75.8% frame generative diffusion patterns.",
        "CONCLUSION: Plain English explains why smooth lighting fools viewers while per-frame inspection exposes synthesis."
    ], size=10.5, color=WHITE, gap=8)

    add_card(s7, Inches(5.22), Inches(1.24), Inches(7.51), Inches(5.78), "LIVE VIDEO TAB · DUAL TEMPORAL PROOF + EMBEDDED PLAYER", CYAN)
    add_pic_fit(s7, SS_DIR / "v24_video_proof.png", Inches(5.36), Inches(1.66), Inches(7.23), Inches(5.22))

    set_notes(s7, """[5:55 - 7:10] SLIDE 7 - LIVE DEMO 3: VIDEO TAB (CLICK 'VIDEO' -> CLICK 'DEEPFAKE SWAP')
[LIVE BROWSER ACTION: Click 'Video' tab -> click 'Deepfake Swap':]
"Third, static image detectors miss subtle jitter across motion, so our Video model inspects 16 consecutive timestamps using a face-cropped Bidirectional LSTM paired with keyframe texture probing.

Here on our live demo sample (06_Multimodal_Video_Sample.mp4), the Real column reports 0.995 smooth consecutive lighting coherence—proving why the clip looks seamless at normal playback speed. Yet the Fake column uncovers 73.9% sequential drift and 75.8% keyframe diffusion signatures, yielding a clear 75.8% AI-Generated verdict alongside synchronized playback." """)

    # =========================================================================
    # SLIDE 8: MODEL 4 + DEMO (MULTIMODAL LATE FUSION — 1 SAMPLE)
    # =========================================================================
    s8 = prs.slides.add_slide(blank)
    paint_bg(s8)
    add_header(s8, "Model Demo 4 / 4  ·  Multimodal Audio-Visual Fusion", "Dynamic 3-Stream Late Fusion · Sample: Manipulated AV Clip (81.2%)", 8, "7:10 - 8:25")

    add_card(s8, Inches(0.6), Inches(1.24), Inches(4.45), Inches(5.78), "FUSION ENGINE & SAMPLE PROOF", EMERALD, border=EMERALD)
    add_bullets(s8, Inches(0.78), Inches(1.74), Inches(4.08), Inches(5.05), [
        "MODEL: Blends Visual (35%), Temporal Motion (35%), and Acoustic Speech (30%)—automatically adapting 50/50 if no audio stream exists.",
        "SAFETY MARGIN: Scores in [44%, 56%] defer to INCONCLUSIVE human review.",
        "DEMO: 'Manipulated AV Clip' (06_Multimodal_Video_Sample.mp4) -> Verdict: SPOOF-LIKE (81.2% Risk).",
        "STREAMS: Visual 86.5% (35%) + Temporal 75.8% (35%) + Audio 81.4% (30%) corroborate across sight, motion & sound.",
        "CUSTODY: Issues instant SHA-256 digest and downloadable JSON audit certificate."
    ], size=10.5, color=WHITE, gap=8)

    add_card(s8, Inches(5.22), Inches(1.24), Inches(7.51), Inches(5.78), "LIVE FUSION TAB · PLAIN-ENGLISH PROOF + 3-STREAM WEIGHTS", VIOLET)
    add_pic_fit(s8, SS_DIR / "v24_fusion_proof.png", Inches(5.36), Inches(1.66), Inches(7.23), Inches(5.22))

    set_notes(s8, """[7:10 - 8:25] SLIDE 8 - LIVE DEMO 4: FUSION TAB (CLICK 'FUSION' -> CLICK 'MANIPULATED AV CLIP')
[LIVE BROWSER ACTION: Click 'Fusion' tab -> click 'Manipulated AV Clip':]
"Fourth, attackers frequently dub a cloned voice onto authentic human camera video, defeating visual-only checks. Our Multimodal Fusion engine combines Visual (35%), Temporal Motion (35%), and Acoustic Speech (30%) streams—automatically renormalizing 50/50 if a video has no audio.

Running 'Manipulated AV Clip' live, all three independent checks agree: Visual 86.5%, Temporal 75.8%, and Audio 81.4%, uniting at an 81.2% risk verdict complete with SHA-256 chain-of-custody export." """)

    # =========================================================================
    # SLIDE 9: QUANTITATIVE BENCHMARK & FUSION ADVANTAGE
    # =========================================================================
    s9 = prs.slides.add_slide(blank)
    paint_bg(s9)
    add_header(s9, "Quantitative Validation", "Held-Out 10 Real vs. 10 Fake Suite (80 Clips) & Fusion Gain", 9, "8:25 - 9:15")

    add_card(s9, Inches(0.6), Inches(1.24), Inches(7.75), Inches(5.78), "HELD-OUT BENCHMARK ACCURACY & ROC-AUC (N = 80 TEST CLIPS)", VIOLET)
    add_pic_fit(s9, FIG_DIR / "fig_v23_eval_bank_10v10.png", Inches(0.76), Inches(1.66), Inches(7.43), Inches(5.22))

    add_card(s9, Inches(8.55), Inches(1.24), Inches(4.18), Inches(5.78), "KEY PERFORMANCE FINDINGS", CYAN)
    add_bullets(s9, Inches(8.75), Inches(1.78), Inches(3.78), Inches(5.00), [
        "Image Modality: 95.0% Accuracy · 0.98 ROC-AUC (0.968 AUC across unseen diffusion cohorts).",
        "Audio Modality: 85.0% Accuracy · 0.94 ROC-AUC (0.982 AUC & 5.4% EER across 390 unseen ASVspoof vocoders).",
        "Video-Only Baseline: 60.0% Accuracy · 0.71 AUC under heavy compression (6 false positives on compressed camera clips).",
        "Multimodal Fusion Rescue: Combining sight, motion & sound cuts false positives from 6 to 2—lifting accuracy +20% to 80.0% and 0.93 ROC-AUC!"
    ], size=11, color=WHITE, gap=10)

    set_notes(s9, """[8:25 - 9:15] SLIDE 9 - QUANTITATIVE BENCHMARKS (OPTIONAL: FLASH '10v10 EVAL' TAB)
"To measure real generalization cleanly without dataset leakage, we tested 80 strictly held-out clips—10 Real and 10 Fake per modality. Image reached 95% accuracy and 0.98 ROC-AUC; Audio reached 85% accuracy and 0.94 ROC-AUC against unseen speech synthesizers.

Notice especially how Audio-Visual Fusion rescues compressed video: heavy compression causes single-stream Video accuracy to drop to 60%, yet blending audio and temporal motion drops false positives from 6 down to 2, boosting accuracy by +20 points to 80% and 0.93 ROC-AUC." """)

    # =========================================================================
    # SLIDE 10: LIMITATIONS, CONCLUSION & Q&A
    # =========================================================================
    s10 = prs.slides.add_slide(blank)
    paint_bg(s10)
    add_header(s10, "Project Takeaways & Outlook", "Strengths, Honest Limitations, Future Scope & Conclusion", 10, "9:15 - 10:00")

    add_card(s10, Inches(0.6), Inches(1.26), Inches(5.95), Inches(5.72), "KEY STRENGTHS & CONCLUSION", EMERALD)
    add_bullets(s10, Inches(0.80), Inches(1.80), Inches(5.55), Inches(4.95), [
        "End-to-End Coverage: Unified Image, Voice, Video & Audio-Visual verification inside clean, dedicated tabs.",
        "Explainability First: Balanced Authentic vs. Fake technical signals paired with human-readable conclusions, Grad-CAM, 3D spectrograms, and motion cues.",
        "Privacy & Speed: Fast local execution on standard CPU hardware with cryptographic SHA-256 verification receipts.",
        "Conclusion: Proves reliable forensic AI can be accurate, private, and completely transparent to everyday users."
    ], size=11.3, color=WHITE, gap=11)

    add_card(s10, Inches(6.78), Inches(1.26), Inches(5.95), Inches(5.72), "HONEST LIMITATIONS & FUTURE ROADMAP", AMBER)
    add_bullets(s10, Inches(6.98), Inches(1.80), Inches(5.55), Inches(4.95), [
        "Heavy Social Compression: Low-bitrate H.264 re-encoding degrades single-stream visual textures (mitigated via Audio-Visual Fusion).",
        "Decision Restraint: Borderline cases inside [44%, 56%] deliberately return INCONCLUSIVE for human review rather than guessing.",
        "Future 1: Multi-bitrate H.264/HEVC compression augmentation to improve silent video specificity.",
        "Future 2: Integrate cryptographic C2PA camera provenance signatures alongside statistical signal forensics."
    ], size=11.3, color=WHITE, gap=11)

    set_notes(s10, """[9:15 - 10:00] SLIDE 10 - LIMITATIONS, FUTURE WORK & CLOSING
"In conclusion, VeriSight AI delivers a practical, privacy-preserving synthetic media defense that bridges machine learning rigor with real-world human accountability. By uniting dual Real-and-Fake evidence, plain-English explanations, calibrated multimodal fusion, and local SHA-256 custody in a clean multi-tab workspace, anyone can audit why media is genuine or synthetic.

Going forward, expanding compression-resilient video training and integrating C2PA camera signatures will harden silent-video performance even further. Thank you—I welcome your questions!" """)

    OUT_PPT.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(OUT_PPT))
    print(f"SAVED_PRESENTATION={OUT_PPT} ({OUT_PPT.stat().st_size} bytes)")


if __name__ == "__main__":
    build_presentation()
