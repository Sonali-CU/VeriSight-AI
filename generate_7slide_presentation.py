"""
VeriSight AI (v2.3) — 7-Slide Defense Presentation & Companion Speaker Script Generator
=====================================================================================
Generates:
  1. docs/VeriSight_AI_7Slide_Presentation.pptx (exact 7 widescreen slides + embedded Speaker Notes)
  2. docs/Presentation_Script_7_Slides.md (word-for-word timing cues + live demo actions + Q&A)
  3. docs/Presentation_Script_7_Slides.docx (clean instructor/presenter handout)
"""

from __future__ import annotations

import os
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches as DocInches, Pt as DocPt, RGBColor as DocRGB
from PIL import Image as PILImage
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

PROJECT_ROOT = Path(__file__).resolve().parent
DOCS_DIR = PROJECT_ROOT / "docs"
SHOT_DIR = DOCS_DIR / "screenshots"
FIG_DIR = DOCS_DIR / "figures"
LOGO_PATH = Path(r"C:\Users\DELL\Desktop\images\assets\chanakya_logo.jpg")

OUT_PPTX = DOCS_DIR / "VeriSight_AI_7Slide_Presentation.pptx"
OUT_SCRIPT_MD = DOCS_DIR / "Presentation_Script_7_Slides.md"
OUT_SCRIPT_DOCX = DOCS_DIR / "Presentation_Script_7_Slides.docx"

# Color palette synchronized with the VeriSight AI dark cybersecurity command UI
BG_DARK = RGBColor(0x07, 0x0B, 0x18)
PANEL_DARK = RGBColor(0x0F, 0x17, 0x2A)
CARD_BG = RGBColor(0x13, 0x1E, 0x36)
BORDER_SUBTLE = RGBColor(0x28, 0x3B, 0x60)

CYAN = RGBColor(0x22, 0xD3, 0xEE)
VIOLET = RGBColor(0x8B, 0x5C, 0xF6)
MAGENTA = RGBColor(0xEC, 0x48, 0x99)
EMERALD = RGBColor(0x10, 0xB9, 0x81)
CRIMSON = RGBColor(0xEF, 0x44, 0x44)
AMBER = RGBColor(0xF5, 0x9E, 0x0B)
WHITE = RGBColor(0xF8, 0xFA, 0xFC)
SLATE_LIGHT = RGBColor(0xCB, 0xD5, 0xE1)
MUTED = RGBColor(0x94, 0xA3, 0xB8)


def set_bg(slide):
    bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(7.5))
    bg.fill.solid()
    bg.fill.fore_color.rgb = BG_DARK
    bg.line.fill.background()
    # Subtle top accent bar
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.05))
    bar.fill.solid()
    bar.fill.fore_color.rgb = VIOLET
    bar.line.fill.background()


def add_slide_header(slide, kicker: str, title: str, slide_num: int):
    tb_k = slide.shapes.add_textbox(Inches(0.55), Inches(0.22), Inches(10.5), Inches(0.28))
    tf_k = tb_k.text_frame
    tf_k.margin_left = tf_k.margin_top = tf_k.margin_right = tf_k.margin_bottom = 0
    pk = tf_k.paragraphs[0]
    pk.text = kicker.upper()
    pk.font.name = "Calibri"
    pk.font.size = Pt(10.5)
    pk.font.bold = True
    pk.font.color.rgb = CYAN

    # Slide counter badge
    badge = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(11.65), Inches(0.22), Inches(1.13), Inches(0.32))
    badge.fill.solid()
    badge.fill.fore_color.rgb = CARD_BG
    badge.line.color.rgb = BORDER_SUBTLE
    badge.line.width = Pt(1)
    tf_b = badge.text_frame
    tf_b.margin_top = tf_b.margin_bottom = 0
    tf_b.vertical_anchor = MSO_ANCHOR.MIDDLE
    pb = tf_b.paragraphs[0]
    pb.alignment = PP_ALIGN.CENTER
    pb.text = f"SLIDE {slide_num} / 7"
    pb.font.name = "Consolas"
    pb.font.size = Pt(9.5)
    pb.font.bold = True
    pb.font.color.rgb = CYAN

    tb_t = slide.shapes.add_textbox(Inches(0.55), Inches(0.48), Inches(12.2), Inches(0.55))
    tf_t = tb_t.text_frame
    tf_t.word_wrap = True
    tf_t.margin_left = tf_t.margin_top = tf_t.margin_right = tf_t.margin_bottom = 0
    pt = tf_t.paragraphs[0]
    pt.text = title
    pt.font.name = "Calibri"
    pt.font.size = Pt(22)
    pt.font.bold = True
    pt.font.color.rgb = WHITE

    rule = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.55), Inches(1.06), Inches(12.23), Inches(0.02))
    rule.fill.solid()
    rule.fill.fore_color.rgb = BORDER_SUBTLE
    rule.line.fill.background()


def add_card(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    title: str | None = None,
    title_color: RGBColor = CYAN,
    accent_color: RGBColor | None = None,
    fill_color: RGBColor = CARD_BG,
):
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    card.adjustments[0] = 0.03
    card.fill.solid()
    card.fill.fore_color.rgb = fill_color
    card.line.color.rgb = accent_color if accent_color else BORDER_SUBTLE
    card.line.width = Pt(1.2 if accent_color else 1.0)

    if title:
        tb = slide.shapes.add_textbox(Inches(left + 0.16), Inches(top + 0.10), Inches(width - 0.32), Inches(0.32))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
        p = tf.paragraphs[0]
        p.text = title
        p.font.name = "Calibri"
        p.font.size = Pt(12.5)
        p.font.bold = True
        p.font.color.rgb = title_color
    return card


def add_bullets(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    items: list[tuple[str, str]],
    font_pt: float = 10.5,
    lead_color: RGBColor = WHITE,
    body_color: RGBColor = SLATE_LIGHT,
    space_after: float = 5.0,
):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    for idx, (lead, body) in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        p.line_spacing = 1.15
        if lead:
            r1 = p.add_run()
            r1.text = f"• {lead} "
            r1.font.name = "Calibri"
            r1.font.size = Pt(font_pt)
            r1.font.bold = True
            r1.font.color.rgb = lead_color
        r2 = p.add_run()
        r2.text = body
        r2.font.name = "Calibri"
        r2.font.size = Pt(font_pt)
        r2.font.color.rgb = body_color


def add_metric_pill(slide, left: float, top: float, width: float, height: float, val: str, label: str, accent: RGBColor):
    box = add_card(slide, left, top, width, height, accent_color=accent, fill_color=PANEL_DARK)
    tb = slide.shapes.add_textbox(Inches(left + 0.08), Inches(top + 0.07), Inches(width - 0.16), Inches(height - 0.14))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE

    p1 = tf.paragraphs[0]
    p1.alignment = PP_ALIGN.CENTER
    p1.text = val
    p1.font.name = "Consolas"
    p1.font.size = Pt(15.5)
    p1.font.bold = True
    p1.font.color.rgb = accent

    p2 = tf.add_paragraph()
    p2.alignment = PP_ALIGN.CENTER
    p2.space_before = Pt(2)
    p2.text = label
    p2.font.name = "Calibri"
    p2.font.size = Pt(8.8)
    p2.font.color.rgb = SLATE_LIGHT
    return box


def add_framed_screenshot(
    slide,
    img_path: Path,
    left: float,
    top: float,
    width: float,
    height: float,
    caption: str,
    border_color: RGBColor = BORDER_SUBTLE,
    cap_color: RGBColor = CYAN,
):
    """Places a framed live UI screenshot or chart preserving native aspect ratio without distortion."""
    add_card(slide, left, top, width, height, accent_color=border_color, fill_color=PANEL_DARK)
    pad_x = 0.09
    pad_top = 0.08
    cap_h = 0.30
    inner_w = width - 2 * pad_x
    inner_h = height - pad_top - cap_h - 0.06

    if img_path.is_file():
        with PILImage.open(img_path) as im:
            iw, ih = im.size
        scale = min(inner_w / iw, inner_h / ih)
        draw_w = iw * scale
        draw_h = ih * scale
        px = left + pad_x + (inner_w - draw_w) / 2.0
        py = top + pad_top + (inner_h - draw_h) / 2.0
        slide.shapes.add_picture(str(img_path), Inches(px), Inches(py), width=Inches(draw_w), height=Inches(draw_h))

    tb_cap = slide.shapes.add_textbox(Inches(left + 0.12), Inches(top + height - cap_h - 0.02), Inches(width - 0.24), Inches(cap_h))
    tf_c = tb_cap.text_frame
    tf_c.word_wrap = True
    tf_c.margin_left = tf_c.margin_top = tf_c.margin_right = tf_c.margin_bottom = 0
    tf_c.vertical_anchor = MSO_ANCHOR.MIDDLE
    pc = tf_c.paragraphs[0]
    pc.alignment = PP_ALIGN.CENTER
    pc.text = caption
    pc.font.name = "Calibri"
    pc.font.size = Pt(9.2)
    pc.font.bold = True
    pc.font.color.rgb = cap_color


def add_footer(slide, text: str = "VeriSight AI v2.3  |  Sonali Gupta (CU23BCA0060A)  ·  Chanakya University  ·  http://127.0.0.1:8000"):
    tb = slide.shapes.add_textbox(Inches(0.55), Inches(7.16), Inches(12.23), Inches(0.24))
    tf = tb.text_frame
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.RIGHT
    p.text = text
    p.font.name = "Calibri"
    p.font.size = Pt(8.5)
    p.font.color.rgb = MUTED


def add_speaker_notes(slide, notes_text: str):
    slide.notes_slide.notes_text_frame.text = notes_text.strip()


SPEAKER_SCRIPTS = [
    {
        "num": 1,
        "title": "Title, Identity & Command Center Dashboard",
        "timing": "0:00 – 1:00 (~60 sec)",
        "visual": "01_dashboard_globe.png + Chanakya University Emblem",
        "speech": (
            "Good morning/afternoon respected panel and Dr. Bharath Setturu. I am Sonali Gupta, Register Number "
            "CU23BCA0060A, presenting my BCA capstone project: VeriSight AI v2.3 — an Explainable Multimodal Deepfake "
            "and Generative AI Detection System for Digital Forensics and Cybersecurity.\n\n"
            "As synthetic media rapidly outpaces human perception, investigators face two challenges: generative models create "
            "photorealistic portraits and cloned voices out of thin air, and commercial cloud detectors operate as unexplainable "
            "black boxes. On the right is our live web interface running locally on CPU at http://127.0.0.1:8000. It pairs "
            "an interactive Three.js 3D holographic globe with real-time neural domain telemetry across Image, Audio, Temporal Video, "
            "and Multimodal Late Fusion — built so everything executes offline on a standard student laptop with zero privacy leaks."
        ),
        "cue": "Point to the 3D Holographic Globe and the four modality benchmark cards on the Dashboard screenshot.",
    },
    {
        "num": 2,
        "title": "Problem Statement, Four-Class Taxonomy & System Architecture",
        "timing": "1:00 – 2:10 (~70 sec)",
        "visual": "fig_v2_system_architecture.png + 12_fastapi_swagger_docs.png",
        "speech": (
            "Before building v2.3, we audited prior baseline detectors and uncovered four critical failure modes: First, models trained "
            "only on FaceForensics++ face-swaps failed completely on full-scene diffusion images like GPT-Image portraits. Second, blending "
            "a trained Log-Mel CNN with an untrained Wav2Vec 2.0 projection head injected roughly 50% random noise into audio scores. Third, "
            "evaluating 1080p room videos without face cropping dropped deepfake ROC-AUC to 0.4691 — worse than guessing. And fourth, a "
            "legacy checkerboard metric returned a mathematically constant 0.1000 on every image.\n\n"
            "To solve this rigorously, VeriSight AI introduces a clean Four-Class Taxonomy: Authentic Real, Facial Deepfake, AI-Generated, "
            "and an ethical Inconclusive zone between 0.44 and 0.56. On the right, you see our four-tier non-blocking FastAPI architecture "
            "paired with the live Swagger OpenAPI interface at /docs, using threadpool offloading and Lock-guarded lazy singletons."
        ),
        "cue": "Trace Tier 1 (React 3D UI) -> Tier 2 (FastAPI Threadpool Gateway) -> Tier 3 (Visual/Video/Audio Models) -> Tier 4 (Proof Synthesis).",
    },
    {
        "num": 3,
        "title": "Image & Generative AI Forensics — Proof Beyond Human Eyes",
        "timing": "2:10 – 3:30 (~80 sec)",
        "visual": "02_analyze_image_real_gradcam.png + 03_analyze_image_ai_insta.png",
        "speech": (
            "Turning to Visual Forensics on Slide 3: instead of relying on a single classifier, we fuse a Face-ROI-cropped FaceForensics++ "
            "EfficientNet-B0 backbone with our newly trained 2,570-dimensional Dual-Scale GenAI Diffusion Classifier. It combines global 224px "
            "context, native 256px skin-pore texture crops, and 10 physical signals including a fixed 2D Hann-windowed FFT radial decay slope "
            "and 3x3 SRM sensor residuals. Crucially, we trained with in-memory JPEG Q70–94 recompression augmentation so the model never "
            "cheats on PNG-versus-JPEG format artifacts.\n\n"
            "On 138 strictly held-out modern images, this delivers 0.9682 ROC-AUC and 91.30% accuracy with the FFT guard — achieving 100% on "
            "unseen SDXL, Midjourney v6, FLUX.1-dev, and ChatGPT scenes. Looking at the live UI screenshots: at top right, an authentic "
            "photograph scores 75.2% real with natural optical falloff (-102.8 dB). At bottom right, a hyper-realistic AI influencer portrait "
            "is caught as AI_GENERATED (57.6%) with measurable proof: an elevated high-frequency FFT ratio of 0.784 and flattened slope (-48.0 dB), "
            "accompanied by a Layer-4 Grad-CAM spatial attention heatmap."
        ),
        "cue": "Compare the green AUTHENTIC_REAL proof card (top screenshot) directly against the violet AI_GENERATED proof card (bottom screenshot).",
    },
    {
        "num": 4,
        "title": "Supervised Acoustic Hybrid & Interactive 3D Spectrogram UI",
        "timing": "3:30 – 4:45 (~75 sec)",
        "visual": "05_analyze_audio_spoof_spectrogram.png + 06_analyze_audio_real_3d_spectrogram.png",
        "speech": (
            "For Audio Forensics on Slide 4, we eliminated untrained projection noise by training a supervised MLP head over frozen 1,536-dimensional "
            "WAV2VEC2_BASE transformer embeddings on speaker- and attack-disjoint ASVspoof 2019 Logical Access data. On 390 strictly unseen eval clips "
            "spanning spoofing attacks A07 through A19, our Log-Mel CNN alone reached 0.9268 ROC-AUC, while the trained Wav2Vec 2.0 head reached 0.9611. "
            "Combining them in a 45/55 hybrid pushed unseen-attack generalization to 0.9819 ROC-AUC, 5.38% Equal Error Rate, and 93.33% accuracy — "
            "plus 100% detection across 12 unseen WaveFake neural vocoder clips.\n\n"
            "In the live UI screenshots on the right: the top capture exposes a neural TTS voice clone at 91.7% AI-generated confidence — proving "
            "CNN spoof risk of 99.9%, Wav2Vec2 85.0%, high-band truncation above 4 kHz, and displaying its 2D Log-Mel spectrogram. Below it, genuine "
            "human speech verifies as AUTHENTIC_REAL at 96.0% inside our interactive Three.js 3D Acoustic Topography viewer."
        ),
        "cue": "Point out the 2D Log-Mel vs 3D Frequency Mesh toggle and the CNN (45%) + Wav2Vec2 (55%) numeric breakdown cards.",
    },
    {
        "num": 5,
        "title": "Face-Cropped Temporal BiLSTM & Generative Video Detection",
        "timing": "4:45 – 5:55 (~70 sec)",
        "visual": "07_analyze_video_midjourney_ai.png + 08_analyze_video_frame_timeline.png",
        "speech": (
            "Slide 5 addresses video disinformation across two paradigms: face-swap temporal manipulation and end-to-end generative AI videos. "
            "Our 16-frame Temporal Bidirectional LSTM achieved 93.75% test accuracy and 0.9844 ROC-AUC on source-disjoint FaceForensics++ videos. "
            "When evaluating Google/Jigsaw DeepfakeDetection scenes where actors sit far from the camera, automated 1.45x Haar Face-ROI cropping lifted "
            "ROC-AUC from 0.4691 to 0.7284. Simultaneously, adding a Dual-Scale GenAI temporal probe enabled 100% detection across all 7 held-out "
            "Midjourney AI videos. By replacing slow random seeking with single-pass capture.grab() stepping, CPU frame-scan time dropped over 3x "
            "from 10.65 seconds down to 3.37 seconds.\n\n"
            "In the right screenshots, VeriSight AI distinguishes both threats cleanly in the UI: a generative Midjourney animation is flagged at "
            "98.3% AI_GENERATED at top, while a manipulated political interview deepfake is pinpointed at 84.5% across an 8-frame temporal anomaly timeline."
        ),
        "cue": "Point to the 8-frame per-index risk cards (83%–92% risk) in the bottom screenshot and the 98.3% GenAI Video Probe badge above it.",
    },
    {
        "num": 6,
        "title": "Dynamic Late Fusion & Cryptographic SHA-256 Reports",
        "timing": "5:55 – 6:55 (~60 sec)",
        "visual": "09_analyze_multimodal_fusion.png + 10_forensic_reports_audit.png",
        "speech": (
            "Slide 6 brings all streams together through Dynamic Late Fusion. Our fusion engine weighs Visual frames at 35%, 16-frame Temporal "
            "BiLSTM dynamics at 35%, and our Audio Hybrid at 30%. Using ffprobe, if a video has no audio track, weights automatically re-normalize to "
            "50/50 without crashing or diluting scores. Any borderline aggregate inside 0.44 to 0.56 triggers an ethical INCONCLUSIVE safety verdict "
            "to prevent false accusations.\n\n"
            "As seen at top right, inspecting the multimodal deepfake clip reports each stream individually — Visual 86.5%, Temporal 75.8%, "
            "Acoustic 81.4% — yielding a verified 81.2% composite spoof verdict. Every inspection automatically computes an immediate 64-character "
            "SHA-256 bitstream hash logged inside the Forensic Reports tab at bottom right, where investigators can export an immutable JSON "
            "audit certificate in one click."
        ),
        "cue": "Highlight the 35% / 35% / 30% fusion stream cards (top) and the Export Audit Certificate (.json) button + SHA-256 chain (bottom).",
    },
    {
        "num": 7,
        "title": "Automated Testing, Honest Limitations & Conclusion",
        "timing": "6:55 – 8:00 (~65 sec)",
        "visual": "11_methodology_architecture.png + fig_v2_video_and_latency.png",
        "speech": (
            "Finally, Slide 7 summarizes engineering rigor, honest scientific boundaries, and future direction. All API routes, preprocessors, "
            "Wav2Vec 2.0 latent shapes, Hann-FFT physics, and forensic proof cards are verified by 17 passing Pytest integration and unit tests, "
            "alongside nearly 3x CPU latency reduction — cutting full multimodal fusion from 18.11 seconds to 6.55 seconds on CPU.\n\n"
            "In keeping with academic honesty, we document key limitations: heavy H.264/social-media compression degrades real-world video frame "
            "accuracy, our FF++ BiLSTM test subset comprises 32 videos pending Celeb-DF v2 clearance, and MediaPipe 468-point blink/lip kinematics "
            "remain an offline module to keep live scans responsive. Future work will integrate Celeb-DF v2 scaling, asynchronous multi-face blink "
            "telemetry, and cryptographic C2PA manifest parsing. Thank you — I welcome your questions and can now demonstrate the live web app."
        ),
        "cue": "Conclude calmly, gesture to the live Benchmark UI/Latency chart, and offer to switch to http://127.0.0.1:8000 for live examiner testing.",
    },
]


def build_pptx():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # -------------------------------------------------------------------------
    # SLIDE 1: TITLE, ACADEMIC IDENTITY & LIVE COMMAND DASHBOARD UI
    # -------------------------------------------------------------------------
    s1 = prs.slides.add_slide(blank)
    set_bg(s1)
    add_slide_header(s1, "Chanakya University · School of Engineering · BCA Capstone Defense", "VeriSight AI v2.3: Explainable Multimodal Deepfake & GenAI Forensics", 1)

    # University Logo + Program Card (Left Top)
    add_card(s1, 0.55, 1.25, 5.45, 1.05, fill_color=PANEL_DARK)
    if LOGO_PATH.is_file():
        # Clean white pill container so Chanakya crest looks sharp against dark UI
        pill = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.70), Inches(1.36), Inches(1.32), Inches(0.83))
        pill.fill.solid()
        pill.fill.fore_color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        pill.line.fill.background()
        with PILImage.open(LOGO_PATH) as im:
            iw, ih = im.size
        sc = min(1.22 / iw, 0.74 / ih)
        s1.shapes.add_picture(
            str(LOGO_PATH),
            Inches(0.70 + (1.32 - iw * sc) / 2),
            Inches(1.36 + (0.83 - ih * sc) / 2),
            width=Inches(iw * sc),
            height=Inches(ih * sc),
        )
    tb_uni = s1.shapes.add_textbox(Inches(2.15), Inches(1.35), Inches(3.75), Inches(0.86))
    tf_u = tb_uni.text_frame
    tf_u.word_wrap = True
    pu1 = tf_u.paragraphs[0]
    pu1.text = "CHANAKYA UNIVERSITY, BENGALURU"
    pu1.font.size = Pt(11.5)
    pu1.font.bold = True
    pu1.font.color.rgb = CYAN
    pu2 = tf_u.add_paragraph()
    pu2.text = "Department of Computer Science & Applications\nBCA Capstone Project (Batch 2023–2027)"
    pu2.font.size = Pt(9.8)
    pu2.font.color.rgb = SLATE_LIGHT

    # Hero Tagline + Credentials Card (Left Middle)
    add_card(s1, 0.55, 2.45, 5.45, 3.05, title="See Beyond the Fake — Catching What Human Eyes & Ears Miss", title_color=WHITE)
    add_bullets(
        s1,
        0.72,
        2.92,
        5.10,
        2.45,
        [
            ("Student Investigator:", "Sonali Gupta (Register No.: CU23BCA0060A)"),
            ("Project Supervisor:", "Dr. Bharath Setturu · School of Engineering"),
            ("Core Forensic Shift:", "Separates Authentic Real, Facial Deepfake & AI-Generated content with per-file numeric proof."),
            ("Execution Platform:", "100% Local CPU Web Lab (FastAPI + PyTorch + React 19 + Three.js) at http://127.0.0.1:8000"),
            ("Repository:", "github.com/Sonali-CU/VeriSight-AI"),
        ],
        font_pt=10.3,
        lead_color=CYAN,
        space_after=5.5,
    )

    # Bottom Metric Strip (Left Bottom)
    add_metric_pill(s1, 0.55, 5.68, 1.72, 1.32, "0.9682", "GenAI Test AUC\n(N=138 Unseen)", VIOLET)
    add_metric_pill(s1, 2.41, 5.68, 1.72, 1.32, "0.9819", "Audio Hybrid AUC\n(5.38% Unseen EER)", CYAN)
    add_metric_pill(s1, 4.28, 5.68, 1.72, 1.32, "17 / 17", "Pytest Passed\n(~3x CPU Speedup)", EMERALD)

    # Large Live UI Screenshot (Right)
    add_framed_screenshot(
        s1,
        SHOT_DIR / "01_dashboard_globe.png",
        6.18,
        1.25,
        6.60,
        5.75,
        "Live Web UI Dashboard · Interactive 3D Three.js Holographic Globe, Eye Symbol & Modality Telemetry",
        border_color=VIOLET,
        cap_color=CYAN,
    )
    add_footer(s1)
    add_speaker_notes(s1, SPEAKER_SCRIPTS[0]["speech"])

    # -------------------------------------------------------------------------
    # SLIDE 2: PROBLEM STATEMENT, FOUR-CLASS TAXONOMY & SYSTEM ARCHITECTURE
    # -------------------------------------------------------------------------
    s2 = prs.slides.add_slide(blank)
    set_bg(s2)
    add_slide_header(s2, "Slide 2 · Motivation & System Engineering", "Baseline Failure Modes Solved, 4-Class Taxonomy & Non-Blocking Architecture", 2)

    add_card(s2, 0.55, 1.25, 5.35, 3.05, title="Critical Baseline Failure Modes Addressed", title_color=CRIMSON, accent_color=CRIMSON)
    add_bullets(
        s2,
        0.72,
        1.70,
        5.00,
        2.50,
        [
            ("Cross-Paradigm Blindness:", "FF++ face-crop models failed on full-portrait AI diffusion (AI_InstaInfluencer.png misscored 0.388)."),
            ("Untrained Audio Dilution:", "Random orthogonal Wav2Vec2 head injected ~50% noise onto trained CNN predictions."),
            ("Uncropped Video Dilution:", "Tiny 1080p background faces dropped raw DFD video ROC-AUC to 0.4691 (below chance)."),
            ("Broken Heuristic & Latency:", "Legacy percentile mask locked at 0.1000 constant; eager loading & seeking stalled CPU >18s."),
        ],
        font_pt=10.0,
        lead_color=AMBER,
        space_after=5.0,
    )

    add_card(s2, 0.55, 4.45, 5.35, 2.55, title="Four-Class Audited Decision Taxonomy", title_color=EMERALD, accent_color=EMERALD)
    add_bullets(
        s2,
        0.72,
        4.90,
        5.00,
        2.00,
        [
            ("AUTHENTIC_REAL (Emerald):", "Genuine camera & speech within natural 1/f & formant bounds."),
            ("FACIAL_DEEPFAKE (Crimson):", "Face-swap CNN or 16-frame Face-ROI BiLSTM anomaly dominates."),
            ("AI_GENERATED (Violet):", "Dual-Scale diffusion, GPT-Image, or Wav2Vec2 vocoder signatures."),
            ("INCONCLUSIVE (Amber [0.44, 0.56]):", "Ethical safety margin avoiding false accusation on edge media."),
        ],
        font_pt=10.0,
        lead_color=CYAN,
        space_after=4.5,
    )

    add_framed_screenshot(
        s2,
        FIG_DIR / "fig_v2_system_architecture.png",
        6.08,
        1.25,
        6.70,
        3.25,
        "VeriSight AI v2.3 Four-Tier Non-Blocking Pipeline (Lazy Lock Singletons + Threadpool Offload)",
        border_color=CYAN,
        cap_color=CYAN,
    )
    add_framed_screenshot(
        s2,
        SHOT_DIR / "12_fastapi_swagger_docs.png",
        6.08,
        4.62,
        6.70,
        2.38,
        "Live FastAPI OpenAPI / Swagger Docs (http://127.0.0.1:8000/docs) · Zero SSL Warnings",
        border_color=BORDER_SUBTLE,
        cap_color=EMERALD,
    )
    add_footer(s2)
    add_speaker_notes(s2, SPEAKER_SCRIPTS[1]["speech"])

    # -------------------------------------------------------------------------
    # SLIDE 3: IMAGE & GENAI FORENSICS + LIVE UI PROOF SCREENSHOTS
    # -------------------------------------------------------------------------
    s3 = prs.slides.add_slide(blank)
    set_bg(s3)
    add_slide_header(s3, "Slide 3 · Visual & Generative AI Specialist", "Dual-Scale Image Forensics: Real Camera Physics vs. Diffusion Synthesis", 3)

    add_card(s3, 0.55, 1.25, 5.15, 4.15, title="Dual-Domain Pipeline & Anti-Shortcut Defense", title_color=VIOLET, accent_color=VIOLET)
    add_bullets(
        s3,
        0.72,
        1.72,
        4.82,
        3.55,
        [
            ("Face-ROI FF++ Backbone:", "1.45x Haar face cropping focuses Spatial EfficientNet-B0 on manipulation seams; capped 512px Layer-4 Grad-CAM."),
            ("Dual-Scale GenAI Head (2570-d):", "Concatenates L2-normalized Global (224px) + Native Crop (256px) embeddings with 10 physical features."),
            ("Fixed 2D Hann-FFT & SRM Math:", "Replaces constant 0.1000 bug with Hann-windowed 2D FFT spectral ratio, azimuthal 1/f slope, and 3x3 SRM residuals."),
            ("Anti-JPEG Shortcut Guarantee:", "In-memory JPEG Q70–94 aug + Dual-Evidence FFT guard stops PNG-vs-JPEG bias while catching photorealistic AI."),
        ],
        font_pt=10.2,
        lead_color=CYAN,
        space_after=6.0,
    )

    add_metric_pill(s3, 0.55, 5.56, 1.63, 1.44, "0.9682", "Held-Out ROC-AUC\n(N=138 Unseen)", VIOLET)
    add_metric_pill(s3, 2.31, 5.56, 1.63, 1.44, "91.30%", "Acc w/ FFT Guard\n(JPEG Q85 Robust)", EMERALD)
    add_metric_pill(s3, 4.07, 5.56, 1.63, 1.44, "100%", "SDXL, FLUX, MJv6\n& GPT-Image Recall", CYAN)

    add_framed_screenshot(
        s3,
        SHOT_DIR / "02_analyze_image_real_gradcam.png",
        5.88,
        1.25,
        6.90,
        2.80,
        "UI Case 1 (Real Camera Photo): AUTHENTIC_REAL 75.2% · FFT 0.535, Slope -102.8 dB, Grad-CAM",
        border_color=EMERALD,
        cap_color=EMERALD,
    )
    add_framed_screenshot(
        s3,
        SHOT_DIR / "03_analyze_image_ai_insta.png",
        5.88,
        4.18,
        6.90,
        2.82,
        "UI Case 2 (AI Influencer Portrait): AI_GENERATED 57.6% · FFT Ratio 0.784 > 0.72, Slope -48.0 dB",
        border_color=VIOLET,
        cap_color=MAGENTA,
    )
    add_footer(s3)
    add_speaker_notes(s3, SPEAKER_SCRIPTS[2]["speech"])

    # -------------------------------------------------------------------------
    # SLIDE 4: SUPERVISED AUDIO HYBRID & 2D/3D SPECTROGRAM UI
    # -------------------------------------------------------------------------
    s4 = prs.slides.add_slide(blank)
    set_bg(s4)
    add_slide_header(s4, "Slide 4 · Acoustic Spoof Forensics", "45% Log-Mel CNN + 55% Supervised Wav2Vec 2.0 Hybrid & 3D Spectrogram", 4)

    add_card(s4, 0.55, 1.25, 5.15, 4.15, title="Supervised Audio Hybrid Architecture", title_color=CYAN, accent_color=CYAN)
    add_bullets(
        s4,
        0.72,
        1.72,
        4.82,
        3.55,
        [
            ("Stream A — 64-Band Log-Mel CNN (45%):", "Evaluates exact 2.0s [0:32000] windows (n_fft=512) matching train_audio_cnn.py (0.9660 Dev AUC)."),
            ("Stream B — Trained Wav2Vec 2.0 Head (55%):", "Replaced random MLP with 1536->256->64->2 head trained on ASVspoof 2019 LA (0.9611 unseen AUC alone)."),
            ("Complementary Unseen Coverage:", "Fusing CNN + Wav2Vec2 catches unseen neural vocoders A08, A11, A13, A14 (100%) and A17–A18 (86.7%)."),
            ("Root-Cause Forensic Physics:", "Reports frame cosine smoothness, >4 kHz high-band fraction, and spectral centroid in clear UI proof cards."),
        ],
        font_pt=10.2,
        lead_color=CYAN,
        space_after=6.0,
    )

    add_metric_pill(s4, 0.55, 5.56, 1.63, 1.44, "0.9819", "Unseen Eval AUC\n(N=390 · A07–A19)", CYAN)
    add_metric_pill(s4, 2.31, 5.56, 1.63, 1.44, "5.38%", "Unseen Eval EER\n(93.33% Accuracy)", EMERALD)
    add_metric_pill(s4, 4.07, 5.56, 1.63, 1.44, "12 / 12", "WaveFake Unseen\nVocoder Recall", VIOLET)

    add_framed_screenshot(
        s4,
        SHOT_DIR / "05_analyze_audio_spoof_spectrogram.png",
        5.88,
        1.25,
        6.90,
        2.80,
        "UI Case 3 (AI TTS Clone): AI_GENERATED 91.7% · CNN 99.9%, W2V2 85.0%, 10.1% >4kHz + 2D Log-Mel",
        border_color=CRIMSON,
        cap_color=MAGENTA,
    )
    add_framed_screenshot(
        s4,
        SHOT_DIR / "06_analyze_audio_real_3d_spectrogram.png",
        5.88,
        4.18,
        6.90,
        2.82,
        "UI Case 4 (Human Voice): AUTHENTIC_REAL 96.0% · Interactive 3D Three.js Frequency Mesh",
        border_color=EMERALD,
        cap_color=EMERALD,
    )
    add_footer(s4)
    add_speaker_notes(s4, SPEAKER_SCRIPTS[3]["speech"])

    # -------------------------------------------------------------------------
    # SLIDE 5: VIDEO TEMPORAL BILSTM + MIDJOURNEY VIDEO DETECTION UI
    # -------------------------------------------------------------------------
    s5 = prs.slides.add_slide(blank)
    set_bg(s5)
    add_slide_header(s5, "Slide 5 · Temporal & Generative Video Analysis", "16-Frame Face-ROI BiLSTM, Midjourney Video Probe & 3x Decoding Speedup", 5)

    add_card(s5, 0.55, 1.25, 5.15, 4.15, title="Dual Video Forensic Engines", title_color=MAGENTA, accent_color=MAGENTA)
    add_bullets(
        s5,
        0.72,
        1.72,
        4.82,
        3.55,
        [
            ("16-Frame Temporal BiLSTM:", "Evaluates sequential 1280-d FF++ face embeddings; reaches 93.75% test acc & 0.9844 AUC on n=32 disjoint FF++ videos."),
            ("Haar 1.45x Face-ROI Cropping:", "Detects center-frame actor to focus BiLSTM on small faces, lifting DFD+Demo ROC-AUC from 0.4691 to 0.7284."),
            ("GenAI Video Frame Probe:", "Dual-Scale classifier inspects 3 full frames, flagging 7/7 (100%) unseen Midjourney AI videos."),
            ("3x Speed Optimization & EAR/MAR:", "Sequential capture.grab() cuts frame scan 10.65s -> 3.37s; offline MediaPipe computes 468-pt EAR blink plots."),
        ],
        font_pt=10.2,
        lead_color=CYAN,
        space_after=6.0,
    )

    add_metric_pill(s5, 0.55, 5.56, 1.63, 1.44, "0.9844", "FF++ BiLSTM AUC\n(93.75% Test Acc)", CYAN)
    add_metric_pill(s5, 2.31, 5.56, 1.63, 1.44, "100%", "Midjourney Video\n(7/7 Unseen MP4s)", VIOLET)
    add_metric_pill(s5, 4.07, 5.56, 1.63, 1.44, "3.37 s", "Frame Video Scan\n(Down from 10.65s)", EMERALD)

    add_framed_screenshot(
        s5,
        SHOT_DIR / "07_analyze_video_midjourney_ai.png",
        5.88,
        1.25,
        6.90,
        2.80,
        "UI Case 5 (Midjourney AI MP4): AI_GENERATED 98.3% · Dual-Scale Video Probe & Coherence 0.988",
        border_color=VIOLET,
        cap_color=CYAN,
    )
    add_framed_screenshot(
        s5,
        SHOT_DIR / "08_analyze_video_frame_timeline.png",
        5.88,
        4.18,
        6.90,
        2.82,
        "UI Case 6 (Manipulated Face Swap): 84.5% Fake Risk Across 8-Frame Temporal Anomaly Timeline",
        border_color=CRIMSON,
        cap_color=CRIMSON,
    )
    add_footer(s5)
    add_speaker_notes(s5, SPEAKER_SCRIPTS[4]["speech"])

    # -------------------------------------------------------------------------
    # SLIDE 6: MULTIMODAL LATE FUSION & CRYPTOGRAPHIC SHA-256 REPORTS UI
    # -------------------------------------------------------------------------
    s6 = prs.slides.add_slide(blank)
    set_bg(s6)
    add_slide_header(s6, "Slide 6 · Late Fusion & Chain-of-Custody Governance", "Dynamic 35/35/30 Fusion, Ethical Margin & Cryptographic Audit Trail", 6)

    add_card(s6, 0.55, 1.25, 5.15, 4.15, title="Dynamic Synthesis & Forensic Provenance", title_color=EMERALD, accent_color=EMERALD)
    add_bullets(
        s6,
        0.72,
        1.72,
        4.82,
        3.55,
        [
            ("Weighted Cross-Modal Synthesis:", "Combines Visual frames (35%), Temporal BiLSTM (35%), and Acoustic Hybrid (30%) in late_fusion.py."),
            ("ffprobe Silent-Track Normalization:", "Automatically detects missing audio streams and re-normalizes seamlessly to 50% Visual / 50% Temporal."),
            ("Ethical [0.44, 0.56] Safety Buffer:", "Forces INCONCLUSIVE status inside the ambiguity boundary to safeguard against false attribution."),
            ("SHA-256 Chain-of-Custody:", "Generates immediate 64-char SHA-256 hashes, audit timeline history, and 1-click JSON forensic certificates."),
        ],
        font_pt=10.2,
        lead_color=CYAN,
        space_after=6.0,
    )

    add_metric_pill(s6, 0.55, 5.56, 1.63, 1.44, "35/35/30", "Vis / Temp / Audio\n(50/50 When Silent)", CYAN)
    add_metric_pill(s6, 2.31, 5.56, 1.63, 1.44, "81.2%", "Live Deepfake MP4\nMultimodal Verdict", MAGENTA)
    add_metric_pill(s6, 4.07, 5.56, 1.63, 1.44, "SHA-256", "Immutable Digest\n& JSON Certificate", EMERALD)

    add_framed_screenshot(
        s6,
        SHOT_DIR / "09_analyze_multimodal_fusion.png",
        5.88,
        1.25,
        6.90,
        2.80,
        "UI Case 7 (Late Fusion): 81.2% Composite Spoof (Vis 86.5% · Temp 75.8% · Audio 81.4%)",
        border_color=MAGENTA,
        cap_color=CYAN,
    )
    add_framed_screenshot(
        s6,
        SHOT_DIR / "10_forensic_reports_audit.png",
        5.88,
        4.18,
        6.90,
        2.82,
        "UI Tab (Forensic Reports): Session SHA-256 Custody Log & 1-Click JSON Certificate Export",
        border_color=EMERALD,
        cap_color=EMERALD,
    )
    add_footer(s6)
    add_speaker_notes(s6, SPEAKER_SCRIPTS[5]["speech"])

    # -------------------------------------------------------------------------
    # SLIDE 7: TESTING, HONEST LIMITATIONS, CONCLUSION & LIVE BENCHMARK VIEW
    # -------------------------------------------------------------------------
    s7 = prs.slides.add_slide(blank)
    set_bg(s7)
    add_slide_header(s7, "Slide 7 · Verification, Limitations & Conclusion", "17/17 Automated Verification, Honest Scientific Scope & Next Milestones", 7)

    add_card(s7, 0.55, 1.25, 3.92, 2.65, title="Engineering Verification & Speed", title_color=EMERALD, accent_color=EMERALD)
    add_bullets(
        s7,
        0.70,
        1.68,
        3.62,
        2.12,
        [
            ("17 / 17 Pytest Passed:", "test_api (7), preprocessing (2), wav2vec2 (2), realistic forensics (6) verified in 114.67s on CPU."),
            ("~3x Lower Latency:", "Fusion reduced 18.11s -> 6.55s; warmed images 0.55s–1.24s."),
            ("Zero-Warning Local App:", "Served on http://127.0.0.1:8000 (15.6\" FHD UX)."),
        ],
        font_pt=9.8,
        lead_color=CYAN,
        space_after=4.5,
    )

    add_card(s7, 4.68, 1.25, 4.00, 2.65, title="Honest Scientific Limitations", title_color=AMBER, accent_color=AMBER)
    add_bullets(
        s7,
        4.83,
        1.68,
        3.70,
        2.12,
        [
            ("Heavy Re-Compression:", "DFD compressed frames (50%) & Flickr30k (70%) show lower camera margins."),
            ("Compact FF++ Subset:", "32-video BiLSTM test pending Celeb-DF v2 license approval."),
            ("Offline EAR/MAR:", "MediaPipe 468-pt blink analysis runs offline to preserve live speed."),
        ],
        font_pt=9.8,
        lead_color=AMBER,
        space_after=4.5,
    )

    add_card(s7, 8.88, 1.25, 3.90, 2.65, title="Conclusion & Future Roadmap", title_color=VIOLET, accent_color=VIOLET)
    add_bullets(
        s7,
        9.03,
        1.68,
        3.60,
        2.12,
        [
            ("Proven Generalization:", "Bridges Deepfakes, modern GenAI (0.9682 AUC) & Audio (0.9819 AUC) locally."),
            ("Celeb-DF & Multilingual:", "Expand cross-dataset video & noisy non-English audio."),
            ("Async EAR + C2PA:", "Streamline YuNet blink fusion & cryptographic provenance."),
        ],
        font_pt=9.8,
        lead_color=VIOLET,
        space_after=4.5,
    )

    add_framed_screenshot(
        s7,
        SHOT_DIR / "11_methodology_architecture.png",
        0.55,
        4.08,
        6.00,
        2.92,
        "Live UI (About / Methodology Tab): Genuine Held-Out Validation Metrics Displayed On-App",
        border_color=CYAN,
        cap_color=CYAN,
    )
    add_framed_screenshot(
        s7,
        FIG_DIR / "fig_v2_video_and_latency.png",
        6.78,
        4.08,
        6.00,
        2.92,
        "Empirical Impact: Face-ROI Video Gains, 100% Midjourney Video Recall & ~3x CPU Latency Speedup",
        border_color=EMERALD,
        cap_color=EMERALD,
    )
    add_footer(s7)
    add_speaker_notes(s7, SPEAKER_SCRIPTS[6]["speech"])

    assert len(prs.slides) == 7, f"Expected 7 slides, got {len(prs.slides)}"
    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    prs.save(str(OUT_PPTX))
    print(f"Saved 7-slide PPTX -> {OUT_PPTX} ({OUT_PPTX.stat().st_size} bytes)", flush=True)


def build_scripts():
    # 1. Markdown Script
    md_lines = [
        "# VeriSight AI (v2.3) — 7-Slide Defense Presentation & Speaker Script",
        "",
        "**Student Investigator:** Sonali Gupta (Register No.: `CU23BCA0060A`)  ",
        "**Project Supervisor:** Dr. Bharath Setturu · School of Engineering, Chanakya University  ",
        "**Slide Deck:** `docs/VeriSight_AI_7Slide_Presentation.pptx` (7 Slides · Includes Embedded Speaker Notes)  ",
        "**Total Target Presentation Time:** ~7.5 – 8.5 Minutes (+ Live Demo)",
        "",
        "---",
        "",
    ]
    for s in SPEAKER_SCRIPTS:
        md_lines.extend([
            f"## Slide {s['num']}: {s['title']}",
            f"- **Target Pacing:** {s['timing']}",
            f"- **Visual Shown on Slide:** `{s['visual']}`",
            f"- **Presenter Stage Cue:** {s['cue']}",
            "",
            "### Word-for-Word Script",
            "",
            s["speech"],
            "",
            "---",
            "",
        ])
    md_lines.extend([
        "## Live Examiner Q&A Preparation (Concise Answers)",
        "",
        "1. **How does your detector avoid cheating on PNG vs JPEG images?**  ",
        "   During `train_genai_detector.py`, every training sample receives in-memory JPEG recompression augmentation (`Q=70..94`). At inference, our FFT guard requires both `linear_genai >= 0.34` AND high-frequency spectral flattening (`spectral_ratio >= 0.76`, `radial_decay_slope >= -55.0`), verified invariant when re-saving real and AI portraits at JPEG `Q85`.",
        "2. **Why fuse a Log-Mel CNN with Wav2Vec 2.0 instead of relying on Wav2Vec 2.0 alone?**  ",
        "   On unseen `ASVspoof 2019 LA Eval` (`N=390`, `A07–A19`), Wav2Vec 2.0 reached `0.9611` AUC overall but scored `46.7%` individually on `A07/A10/A19`. Blending `45% AudioSpoofCNN + 55% Supervised Wav2Vec 2.0` compensates both blind spots cleanly, lifting combined performance to **`0.9819` ROC-AUC and `5.38%` EER (`93.33%` accuracy)**.",
        "3. **How do you prevent test accuracy leakage across frames from the same video?**  ",
        "   FaceForensics++ uses Union-Find source-video ID clustering (`140 Train / 28 Val / 32 Test`), ASVspoof 2019 LA strictly separates speakers and attack algorithms (`A01–A06` train vs `A07–A19` unseen eval), and GenAI evaluation isolates strictly unseen cohorts (`N=138`) plus 7 held-out Midjourney MP4s.",
    ])
    OUT_SCRIPT_MD.write_text("\n".join(md_lines), encoding="utf-8")
    print(f"Saved Markdown script -> {OUT_SCRIPT_MD} ({OUT_SCRIPT_MD.stat().st_size} bytes)", flush=True)

    # 2. Printable Word Handout Script (.docx)
    doc = Document()
    sec = doc.sections[0]
    sec.top_margin = DocInches(0.75)
    sec.bottom_margin = DocInches(0.75)
    sec.left_margin = DocInches(0.80)
    sec.right_margin = DocInches(0.80)

    NAVY = DocRGB(0x13, 0x29, 0x4B)
    ACCENT = DocRGB(0x1D, 0x4E, 0xD8)
    SLATE = DocRGB(0x33, 0x41, 0x55)

    p_head = doc.add_paragraph()
    p_head.paragraph_format.space_after = DocPt(2)
    r_h = p_head.add_run("VeriSight AI (v2.3) — 7-Slide Presentation Speaker Script")
    r_h.font.name = "Cambria"
    r_h.font.size = DocPt(16)
    r_h.font.bold = True
    r_h.font.color.rgb = NAVY

    p_meta = doc.add_paragraph()
    p_meta.paragraph_format.space_after = DocPt(8)
    r_m = p_meta.add_run(
        "Presenter: Sonali Gupta (CU23BCA0060A)  |  Supervisor: Dr. Bharath Setturu  |  "
        "Chanakya University  |  Target Duration: 7.5–8.5 Minutes"
    )
    r_m.font.size = DocPt(9.5)
    r_m.font.color.rgb = SLATE

    for s in SPEAKER_SCRIPTS:
        ps = doc.add_paragraph()
        ps.paragraph_format.space_before = DocPt(7)
        ps.paragraph_format.space_after = DocPt(2)
        ps.paragraph_format.keep_with_next = True
        rs = ps.add_run(f"Slide {s['num']}: {s['title']}  ({s['timing']})")
        rs.font.name = "Cambria"
        rs.font.size = DocPt(11.5)
        rs.font.bold = True
        rs.font.color.rgb = ACCENT

        pc = doc.add_paragraph()
        pc.paragraph_format.space_after = DocPt(2)
        pc.paragraph_format.keep_with_next = True
        rc1 = pc.add_run("Visuals & Stage Cue: ")
        rc1.font.bold = True
        rc1.font.size = DocPt(9.0)
        rc1.font.color.rgb = NAVY
        rc2 = pc.add_run(f"[{s['visual']}] — {s['cue']}")
        rc2.font.italic = True
        rc2.font.size = DocPt(9.0)
        rc2.font.color.rgb = SLATE

        pb = doc.add_paragraph()
        pb.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        pb.paragraph_format.space_after = DocPt(5)
        pb.paragraph_format.line_spacing = 1.15
        rb = pb.add_run(s["speech"].replace("\n\n", " "))
        rb.font.size = DocPt(10.0)

    pq = doc.add_paragraph()
    pq.paragraph_format.space_before = DocPt(8)
    pq.paragraph_format.space_after = DocPt(3)
    rq = pq.add_run("Prepared Examiner Q&A Talking Points")
    rq.font.name = "Cambria"
    rq.font.size = DocPt(11.5)
    rq.font.bold = True
    rq.font.color.rgb = NAVY

    qas = [
        ("Q1 — Anti-PNG Shortcut Defense:", "Training applies in-memory JPEG Q70–94 compression augmentation, and the runtime FFT guard confirms high-frequency spectral flatness (ratio >= 0.76, slope >= -55.0)."),
        ("Q2 — Why Fuse Log-Mel CNN + Wav2Vec 2.0:", "Wav2Vec2 individually dropped on A07/A10/A19 (46.7% recall), whereas 45% CNN + 55% Supervised Wav2Vec2 achieves 0.9819 ROC-AUC and 5.38% EER across all 13 unseen attacks."),
        ("Q3 — Zero Data Leakage Proof:", "FF++ uses Union-Find video ID clustering; ASVspoof LA isolates speakers & A07–A19 eval attacks; GenAI evaluates strictly unseen cohorts (N=138) + 7 unseen Midjourney videos."),
    ]
    for q, a in qas:
        pq_i = doc.add_paragraph()
        pq_i.paragraph_format.space_after = DocPt(3)
        rq1 = pq_i.add_run(q + " ")
        rq1.font.bold = True
        rq1.font.size = DocPt(9.5)
        rq1.font.color.rgb = NAVY
        rq2 = pq_i.add_run(a)
        rq2.font.size = DocPt(9.5)

    doc.save(str(OUT_SCRIPT_DOCX))
    print(f"Saved Word script handout -> {OUT_SCRIPT_DOCX} ({OUT_SCRIPT_DOCX.stat().st_size} bytes)", flush=True)


if __name__ == "__main__":
    build_pptx()
    build_scripts()
