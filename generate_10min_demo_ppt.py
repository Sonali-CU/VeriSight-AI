"""
Generates the 10-Minute Live Demo Pitch Deck (10 slides + word-for-word speaker notes)
plus an updated empirical chart from models/eval_bank_results.json.
"""

import json
import shutil
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN

PROJECT_ROOT = Path(r"c:\Users\DELL\Desktop\VeriSight_AI_v2_FastAPI_Starter\VeriSight_AI_v2")
EVAL_RESULTS_JSON = PROJECT_ROOT / "models" / "eval_bank_results.json"
FIG_DIR = PROJECT_ROOT / "docs" / "figures"
SS_DIR = PROJECT_ROOT / "docs" / "screenshots"

# Verified current v2.3 live browser screenshots
SRC_DUAL_PROOF = Path(
    r"C:\Users\DELL\.gemini\antigravity\brain\1589a45e-98ac-4a56-a3c4-71fb1619baa5\browser_evidence\6d2eeb37-0fe0-4d43-adae-8e392fb3a693\final_step_48.png"
)
SRC_OVERVIEW_LEDGER = Path(
    r"C:\Users\DELL\.gemini\antigravity\brain\1589a45e-98ac-4a56-a3c4-71fb1619baa5\browser_evidence\6d2eeb37-0fe0-4d43-adae-8e392fb3a693\final_step_20.png"
)


def stage_verified_screenshots():
    SS_DIR.mkdir(parents=True, exist_ok=True)
    if SRC_DUAL_PROOF.is_file():
        shutil.copy2(SRC_DUAL_PROOF, SS_DIR / "v23_dual_evidence_proof.png")
    if SRC_OVERVIEW_LEDGER.is_file():
        shutil.copy2(SRC_OVERVIEW_LEDGER, SS_DIR / "v23_backend_overview_ledger.png")


def generate_eval_bank_chart() -> Path:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    out_chart = FIG_DIR / "fig_v23_eval_bank_10v10.png"
    data = json.loads(EVAL_RESULTS_JSON.read_text(encoding="utf-8"))
    mods = data["modalities"]

    labels = ["Image\n(10R / 10F)", "Audio\n(10R / 10F)", "Video Only\n(10R / 10F)", "AV Fusion\n(10R / 10F)"]
    keys = ["image", "audio", "video", "fusion"]
    accs = [mods[k]["accuracy"] * 100.0 for k in keys]
    aucs = [(mods[k]["roc_auc"] or 0.0) * 100.0 for k in keys]

    plt.style.use("dark_background")
    fig, ax = plt.subplots(figsize=(8.6, 4.4), dpi=220)
    fig.patch.set_facecolor("#090E1D")
    ax.set_facecolor("#0E1529")

    x = np.arange(len(labels))
    w = 0.34
    b1 = ax.bar(x - w / 2, accs, width=w, color="#00E5FF", label="Accuracy (%)", zorder=3)
    b2 = ax.bar(x + w / 2, aucs, width=w, color="#A855F7", label="ROC-AUC (%)", zorder=3)

    for bar in b1:
        h = bar.get_height()
        ax.text(bar.get_x() + bar.get_width() / 2, h + 1.8, f"{h:.1f}%", ha="center", va="bottom", color="#67E8F9", fontsize=9.5, fontweight="bold")
    for bar in b2:
        h = bar.get_height()
        ax.text(bar.get_x() + bar.get_width() / 2, h + 1.8, f"{h:.0f}%", ha="center", va="bottom", color="#D8B4FE", fontsize=9.5, fontweight="bold")

    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=10, color="#F8FAFC", fontweight="bold")
    ax.set_ylim(0, 126)
    ax.set_ylabel("Score (%)", color="#CBD5E1", fontsize=10)
    ax.set_title(
        "Held-Out 10 Real vs. 10 Fake Evaluation Across All 4 Modalities (n = 80)",
        color="#FFFFFF",
        fontsize=12,
        fontweight="bold",
        pad=14,
    )
    ax.grid(axis="y", linestyle="--", alpha=0.25, zorder=0)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#334155")
    ax.spines["bottom"].set_color("#334155")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, 1.01), ncol=2, frameon=True, facecolor="#111A30", edgecolor="#334155", fontsize=9.5)

    # Annotate Fusion advantage over video-only cleanly below the legend row
    ax.annotate(
        "AV Fusion rescues compressed-video\nfalse positives (+20% Acc, +22% AUC)",
        xy=(3 - w / 2 + 0.05, accs[3] + 7.5),
        xytext=(1.55, 92),
        color="#34D399",
        fontsize=8.6,
        fontweight="bold",
        arrowprops=dict(arrowstyle="->", color="#34D399", lw=1.5),
    )

    plt.tight_layout()
    plt.savefig(out_chart, facecolor=fig.get_facecolor())
    plt.close(fig)
    return out_chart


def build_deck():
    stage_verified_screenshots()
    eval_chart_path = generate_eval_bank_chart()

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # Colors
    BG = RGBColor(8, 12, 24)
    CARD = RGBColor(16, 24, 44)
    CARD_ALT = RGBColor(12, 20, 38)
    BORDER = RGBColor(40, 62, 102)
    CYAN = RGBColor(0, 229, 255)
    MAGENTA = RGBColor(236, 72, 153)
    EMERALD = RGBColor(16, 185, 129)
    VIOLET = RGBColor(168, 85, 247)
    AMBER = RGBColor(245, 158, 11)
    WHITE = RGBColor(248, 250, 252)
    MUTED = RGBColor(160, 174, 192)

    def bg_slide(slide):
        r = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
        r.fill.solid()
        r.fill.fore_color.rgb = BG
        r.line.fill.background()

    def header(slide, title, kicker, slide_num, time_hint):
        kb = slide.shapes.add_textbox(Inches(0.65), Inches(0.28), Inches(9.2), Inches(0.32))
        kp = kb.text_frame.paragraphs[0]
        kp.text = kicker.upper()
        kp.font.name = "Arial"
        kp.font.size = Pt(10.5)
        kp.font.bold = True
        kp.font.color.rgb = CYAN

        tb = slide.shapes.add_textbox(Inches(0.65), Inches(0.56), Inches(10.3), Inches(0.55))
        tp = tb.text_frame.paragraphs[0]
        tp.text = title
        tp.font.name = "Arial"
        tp.font.size = Pt(22)
        tp.font.bold = True
        tp.font.color.rgb = WHITE

        badge = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(10.85), Inches(0.36), Inches(1.85), Inches(0.42))
        badge.fill.solid()
        badge.fill.fore_color.rgb = CARD
        badge.line.color.rgb = CYAN
        badge.line.width = Pt(1)
        bt = badge.text_frame
        bt.word_wrap = True
        bp = bt.paragraphs[0]
        bp.alignment = PP_ALIGN.CENTER
        bp.text = f"Slide {slide_num}/10 · {time_hint}"
        bp.font.name = "Arial"
        bp.font.size = Pt(9.5)
        bp.font.bold = True
        bp.font.color.rgb = CYAN

    def card(slide, left, top, width, height, title=None, title_color=CYAN, fill=CARD, border=BORDER):
        c = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
        c.fill.solid()
        c.fill.fore_color.rgb = fill
        c.line.color.rgb = border
        c.line.width = Pt(1.1)
        if title:
            tb = slide.shapes.add_textbox(left + Inches(0.18), top + Inches(0.12), width - Inches(0.36), Inches(0.34))
            p = tb.text_frame.paragraphs[0]
            p.text = title
            p.font.name = "Arial"
            p.font.size = Pt(12.5)
            p.font.bold = True
            p.font.color.rgb = title_color
        return c

    def bullets(slide, left, top, width, height, items, size=11.5, color=MUTED, gap=7):
        tb = slide.shapes.add_textbox(left, top, width, height)
        tf = tb.text_frame
        tf.word_wrap = True
        for i, line in enumerate(items):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.text = line if line.startswith(("•", "1.", "2.", "3.", "4.", "5.", "STEP")) else f"• {line}"
            p.font.name = "Arial"
            p.font.size = Pt(size)
            p.font.color.rgb = color
            p.space_after = Pt(gap)

    def add_pic_fit(slide, img_path: Path, left, top, max_w, max_h):
        if not img_path.is_file():
            return
        from PIL import Image
        with Image.open(img_path) as im:
            iw, ih = im.size
        aspect = iw / ih
        box_aspect = max_w / max_h
        if aspect >= box_aspect:
            w = max_w
            h = max_w / aspect
            dx = 0
            dy = (max_h - h) / 2
        else:
            h = max_h
            w = max_h * aspect
            dx = (max_w - w) / 2
            dy = 0
        slide.shapes.add_picture(str(img_path), left + dx, top + dy, w, h)

    def notes(slide, txt):
        slide.notes_slide.notes_text_frame.text = txt.strip()

    # =========================================================================
    # SLIDE 1: HOOK & TITLE
    # =========================================================================
    s1 = prs.slides.add_slide(blank)
    bg_slide(s1)
    card(s1, Inches(0.7), Inches(0.85), Inches(11.9), Inches(3.35), border=CYAN)
    tb = s1.shapes.add_textbox(Inches(1.05), Inches(1.1), Inches(11.2), Inches(2.8))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "10-MINUTE CAPSTONE PITCH & LIVE DEMO  ·  CHANAKYA UNIVERSITY (BCA)"
    p.font.name = "Arial"
    p.font.size = Pt(12)
    p.font.bold = True
    p.font.color.rgb = CYAN
    p2 = tf.add_paragraph()
    p2.text = "VeriSight AI: See Beyond the Fake"
    p2.font.name = "Arial"
    p2.font.size = Pt(36)
    p2.font.bold = True
    p2.font.color.rgb = WHITE
    p2.space_before = Pt(8)
    p3 = tf.add_paragraph()
    p3.text = (
        "Explainable Multimodal Deepfake & GenAI Forensics — Dual Authentic + Fake Proof,\n"
        "Plain-English Conclusions, Held-Out 80-Sample Benchmark & Live Local Execution"
    )
    p3.font.name = "Arial"
    p3.font.size = Pt(15)
    p3.font.color.rgb = MUTED
    p3.space_before = Pt(10)

    kpis = [
        ("4 MODALITIES", "Image · Audio · Video · AV Fusion", CYAN),
        ("DUAL PROOF", "Real + Fake Signals -> Plain English", EMERALD),
        ("80 EVAL CLIPS", "10 Real + 10 Fake Strictly Held-Out", VIOLET),
        ("100% LOCAL CPU", "FastAPI + React 19 · Zero Cloud Leak", AMBER),
    ]
    for i, (kt, kd, col) in enumerate(kpis):
        x = Inches(0.7 + i * 3.05)
        card(s1, x, Inches(4.55), Inches(2.8), Inches(1.65), kt, col)
        bullets(s1, x + Inches(0.18), Inches(5.08), Inches(2.44), Inches(1.0), [kd], size=12, color=WHITE)

    foot = s1.shapes.add_textbox(Inches(0.75), Inches(6.55), Inches(11.8), Inches(0.4))
    fp = foot.text_frame.paragraphs[0]
    fp.text = "Author: Sonali Gupta (CU23BCA0060A)  |  Supervisor: Dr. Bharath Setturu  |  Live Server: http://127.0.0.1:8000"
    fp.font.name = "Arial"
    fp.font.size = Pt(11)
    fp.font.color.rgb = CYAN
    notes(s1, """[0:00 - 0:45] SLIDE 1 - THE HOOK
"Good morning, everyone. Today a single cloned 5-second voice note or synthetic portrait can bypass human eyes and ears completely. Most existing detectors fail in two opposite ways: either they work only on images and miss voice cloning, OR they act like black boxes—printing '92% Fake' without explaining WHY an analyst or judge should believe it.

Today I am demonstrating VeriSight AI: an explainable multimodal forensic workbench that runs 100% locally on CPU across Images, Audio, Video, and combined Audio-Video streams—and before making any verdict, shows quantitative evidence for BOTH Real AND Fake, followed by a plain-English conclusion pointing directly to those numbers." """)

    # =========================================================================
    # SLIDE 2: WHY VERISIGHT v2.3 STANDS OUT (DIFFERENTIATORS)
    # =========================================================================
    s2 = prs.slides.add_slide(blank)
    bg_slide(s2)
    header(s2, "Three Engineering Differentiators Over Standard Detectors", "WHAT MAKES THIS STAND OUT", 2, "0:45 - 1:45")

    diffs = [
        ("1. BOTH REAL & FAKE EVIDENCE FIRST", EMERALD, [
            "Never shows only suspicious clues in isolation.",
            "Left Card (Emerald): Measures 1/f camera falloff, CMOS residual kurtosis, organic voice harmonics, temporal eye stability.",
            "Right Card (Magenta): Measures generative upsampling excess, vocoder phase breaks, facial warp flicker.",
            "Bottom Box (Plain English): Translates exact numbers into everyday reasoning for non-technical reviewers."
        ]),
        ("2. CLEAN MODEL-AGNOSTIC FRONTEND", CYAN, [
            "Frontend React components never hardcode internal model names (no raw 'EfficientNet' or 'BiLSTM' labels scattered in UI cards).",
            "Section 3B fetches live explanations & architecture specs dynamically from GET /api/v1/system/overview.",
            "Proves genuine Backend/Frontend separation of concerns."
        ]),
        ("3. RIGOROUS 10R + 10F HELD-OUT EVAL", VIOLET, [
            "80 strictly held-out evaluation clips (10 Real + 10 Fake per modality) curated inside data/eval_bank/.",
            "Covers unseen diffusion renders, unseen ASVspoof vocoders, Face-Swap DFD videos, and asymmetric Voice-Dubbed AV attacks.",
            "Calibrated [0.44, 0.56] INCONCLUSIVE margin avoids reckless binary guesses."
        ]),
    ]
    for i, (t, col, items) in enumerate(diffs):
        x = Inches(0.65 + i * 4.1)
        card(s2, x, Inches(1.4), Inches(3.85), Inches(5.4), t, col)
        bullets(s2, x + Inches(0.2), Inches(2.0), Inches(3.45), Inches(4.55), items, size=11.5, color=WHITE, gap=10)

    notes(s2, """[0:45 - 1:45] SLIDE 2 - DIFFERENTIATORS
"Before opening the live app, let me highlight three deliberate engineering choices that set VeriSight apart:
First, dual-sided explainability. A real forensic tool shouldn't cherry-pick clues to confirm suspicion. Every single prediction displays what supports AUTHENTICITY on the left and what points to MANIPULATION on the right—and then summarizes how those numbers decided the outcome in plain English.
Second, clean frontend-backend decoupling. Instead of hardcoding neural model names into React buttons, our frontend focuses strictly on signals, while our backend dynamically serves technical model documentation through a dedicated system overview API.
Third, verifiable evaluation—including an 80-clip held-out test bank of 10 Real and 10 Fake examples across every single modality, plus an Inconclusive margin between 44% and 56%." """)

    # =========================================================================
    # SLIDE 3: 4-TIER ARCHITECTURE DIAGRAM
    # =========================================================================
    s3 = prs.slides.add_slide(blank)
    bg_slide(s3)
    header(s3, "End-to-End 4-Tier Local System Architecture", "SYSTEM DESIGN", 3, "1:45 - 2:45")
    card(s3, Inches(0.65), Inches(1.3), Inches(8.6), Inches(5.65), border=CYAN)
    add_pic_fit(s3, FIG_DIR / "fig_v2_system_architecture.png", Inches(0.8), Inches(1.45), Inches(8.3), Inches(5.35))

    card(s3, Inches(9.45), Inches(1.3), Inches(3.25), Inches(5.65), "LIVE ARCHITECTURE FLEX", EMERALD)
    bullets(s3, Inches(9.65), Inches(1.85), Inches(2.85), Inches(4.9), [
        "Non-blocking FastAPI worker pool offloads heavy CPU inference so Swagger & UI stay responsive.",
        "Lazy thread-safe checkpoint loading prevents startup OOM on laptops.",
        "SHA-256 bitstream hash sealed at ingest for chain-of-custody.",
        "ffprobe silent-video guard renormalizes AV Fusion weights from 35/35/30 to 50/50 automatically.",
        "Compiled React 19 + Three.js production bundle served on single port 8000."
    ], size=11, color=WHITE, gap=10)
    notes(s3, """[1:45 - 2:45] SLIDE 3 - ARCHITECTURE
"Here is how VeriSight is wired under the hood in four clean tiers.
Tier 1 is the React 19 scrollable 3-section UI served directly alongside Tier 2, our asynchronous FastAPI gateway. Whenever media is uploaded, FastAPI hashes the raw bitstream with SHA-256 and dispatches inference inside a threadpool.
Tier 3 routes to specialist engines: Image combines facial crop checks, GenAI diffusion detection, and 2D Hann-windowed FFT spectral analysis; Video runs 16-frame temporal motion continuity; and Audio fuses 64-band Log-Mel frequency analysis with frozen Wav2Vec 2.0 speech transitions.
Tier 4 applies calibrated late fusion—including dynamic re-normalization when a video has no audio track—and emits both technical evidence arrays and plain-English reasoning." """)

    # =========================================================================
    # SLIDE 4: DUAL EVIDENCE + PLAIN-ENGLISH SCREENSHOT EXPLANATION
    # =========================================================================
    s4 = prs.slides.add_slide(blank)
    bg_slide(s4)
    header(s4, "Dual Technical Proof First, Plain-English Conclusion Second", "LIVE UI EVIDENCE DESIGN", 4, "2:45 - 3:45")
    card(s4, Inches(0.65), Inches(1.3), Inches(8.1), Inches(5.65), "VERIFIED LIVE UI CAPTURE (PORT 8000 · DUAL PROOF + GRAD-CAM)", CYAN)
    add_pic_fit(s4, SS_DIR / "v23_dual_evidence_proof.png", Inches(0.8), Inches(1.75), Inches(7.8), Inches(5.05))

    card(s4, Inches(8.95), Inches(1.3), Inches(3.75), Inches(2.7), "1. TECHNICAL TRANSPARENCY", EMERALD)
    bullets(s4, Inches(9.13), Inches(1.8), Inches(3.4), Inches(2.1), [
        "Side-by-side Emerald vs. Magenta columns show exact measurements (-102.8 dB FFT slope, 34.2 SRM kurtosis, 9.0% warp).",
        "Technical Decision Basis shows raw calibrated weights."
    ], size=10.8, color=WHITE, gap=7)

    card(s4, Inches(8.95), Inches(4.18), Inches(3.75), Inches(2.77), "2. LAYMAN INTERPRETATION", VIOLET)
    bullets(s4, Inches(9.13), Inches(4.68), Inches(3.4), Inches(2.15), [
        "Directly beneath technical signals, VeriSight translates numbers into readable prose.",
        "Any decision-maker sees WHY it ruled Authentic or AI-Generated pointing back to measured facts."
    ], size=10.8, color=WHITE, gap=7)
    notes(s4, """[2:45 - 3:45] SLIDE 4 - HOW THE DUAL EVIDENCE SCREEN WORKS
"Let's zoom in on what makes a live prediction trustworthy. In this verified UI capture, on the left in green you see natural camera physics: spectral decay of -102.8 dB following real lens optics and sensor residual kurtosis of 34.2. On the right in magenta you see any manipulation risk metrics.
Immediately below that sits the Technical Decision Basis, followed by 'How VeriSight Reached This Conclusion in Plain English'—connecting the exact slope, kurtosis, and AI score into one human-readable explanation alongside a Grad-CAM facial heatmap." """)

    # =========================================================================
    # SLIDE 5: LIVE DEMO PART 1 PLAYBOOK
    # =========================================================================
    s5 = prs.slides.add_slide(blank)
    bg_slide(s5)
    header(s5, "Live Demo Script — Part 1: Scrollable Forensic Workbench", "SWITCH TO BROWSER NOW (HTTP://127.0.0.1:8000)", 5, "3:45 - 5:45")
    steps_demo1 = [
        ("STEP 1 · SECTION 1 (#overview) [20s]", CYAN, [
            "Point out clean scrollable layout & sticky header.",
            "Click & orbit the 3D Holographic Globe; show 4 modality cards have zero confusing ML jargon."
        ]),
        ("STEP 2 · IMAGE: REAL vs AI RENDER [45s]", EMERALD, [
            "Click 'Real Portrait' -> Verdict: AUTHENTIC_REAL. Read 1 line from Emerald Technical column + Plain-English Conclusion + Grad-CAM.",
            "Click 'GenAI Render' -> Verdict: AI_GENERATED. Show Magenta excess spike & flipped Plain-English proof!"
        ]),
        ("STEP 3 · AUDIO: CLONED VOICE 3D SPECTROGRAM [30s]", VIOLET, [
            "Switch to Audio tab -> click 'Cloned Voice'.",
            "Toggle 3D Acoustic Topography & show calibrated 45%/55% frequency + waveform breakdown."
        ]),
        ("STEP 4 · AV FUSION: COMBINED STREAM [25s]", AMBER, [
            "Switch to AV Fusion -> click 'Manipulated AV Clip'.",
            "Highlight dynamic Visual / Temporal / Audio weights + Export JSON Audit Certificate + SHA-256 seal."
        ]),
    ]
    for i, (st, col, items) in enumerate(steps_demo1):
        row = i // 2
        col_i = i % 2
        x = Inches(0.65 + col_i * 6.1)
        y = Inches(1.38 + row * 2.8)
        card(s5, x, y, Inches(5.9), Inches(2.58), st, col)
        bullets(s5, x + Inches(0.2), y + Inches(0.55), Inches(5.5), Inches(1.9), items, size=11.5, color=WHITE, gap=8)

    notes(s5, """[3:45 - 5:45] SLIDE 5 - LIVE DEMO PART 1 (ALT-TAB TO CHROME AT HTTP://127.0.0.1:8000)
[DO THIS LIVE ON SCREEN — SPEAK WHILE CLICKING:]
1. Start at #overview (20s): "Here is the live VeriSight platform running locally on port 8000. Notice the 3D globe and four clean modality cards—intentionally model-agnostic for non-technical investigators."
2. Scroll to #analyze -> Click "Real Portrait" (25s): "Let's test a genuine camera photo first. Within a second, we get AUTHENTIC_REAL—green column confirms physical optical falloff and camera grain; red stays low; plain English explains why; Grad-CAM maps attention naturally."
3. Click "GenAI Render" (20s): "Now look what happens on an AI render: VeriSight flips to AI_GENERATED, highlights flattened frequency anomalies in magenta, and updates the plain-English reasoning immediately."
4. Click Audio tab -> "Cloned Voice" (30s): "For voice cloning, we combine frequency bands with waveform transitions—and toggle the interactive 3D topography."
5. Click AV Fusion tab -> "Manipulated AV Clip" (25s): "Finally, multimodal fusion balances Visual, Temporal, and Audio streams—plus generates a downloadable SHA-256 Chain-of-Custody JSON report." """)

    # =========================================================================
    # SLIDE 6: LIVE DEMO PART 2 + STRATEGIC BACKEND SHOWCASE
    # =========================================================================
    s6 = prs.slides.add_slide(blank)
    bg_slide(s6)
    header(s6, "Live Demo Part 2: 10v10 Eval Explorer & Strategic Backend Show", "YES — SHOW BACKEND HERE (60-90 SECONDS)", 6, "5:45 - 7:00")

    card(s6, Inches(0.65), Inches(1.35), Inches(6.05), Inches(5.6), "WHY SHOWING THE BACKEND IMPRESSES PANELISTS", EMERALD)
    bullets(s6, Inches(0.85), Inches(1.9), Inches(5.65), Inches(2.3), [
        "Proves 100% real local API (NOT static hardcoded UI or API wrapper).",
        "Demonstrates true MVC/API decoupling: frontend asks GET /api/v1/system/overview for architecture explanations.",
        "Open http://127.0.0.1:8000/docs (Swagger) -> Expand GET /api/v1/system/overview -> Click 'Execute' -> Show live JSON response!",
        "Avoid reading raw .py line-by-line during demo; show live Swagger + Session Ledger instead."
    ], size=11, color=WHITE, gap=7)
    add_pic_fit(s6, SS_DIR / "12_fastapi_swagger_docs.png", Inches(0.85), Inches(4.28), Inches(5.65), Inches(2.5))

    card(s6, Inches(6.9), Inches(1.35), Inches(5.75), Inches(5.6), "SECTION 3: 10R/10F BANK & BACKEND OVERVIEW", CYAN)
    add_pic_fit(s6, SS_DIR / "v23_backend_overview_ledger.png", Inches(7.08), Inches(1.85), Inches(5.4), Inches(3.25))
    bullets(s6, Inches(7.08), Inches(5.2), Inches(5.4), Inches(1.65), [
        "Scroll to #evaluation: Show 4 summary cards (Image/Audio/Video/Fusion 10R+10F) & 'Inspect Live' buttons.",
        "Scroll to #how-it-works: Point out backend-served model stages & Session Ledger tracking every live test we just ran!"
    ], size=10.8, color=WHITE, gap=6)
    notes(s6, """[5:45 - 7:00] SLIDE 6 - LIVE DEMO PART 2 + BACKEND FLEX
[STAY IN BROWSER ON #evaluation AND #how-it-works, THEN SWITCH TAB TO /docs:]
"Next, let's scroll down to Section 3—Evaluation & How It Works (40s). Notice all four modality cards summarize 10 Real vs 10 Fake held-out samples each—80 test cases total—and every single row has an 'Inspect Live' button. Below that sits our dynamic pipeline explanation AND our live Session Verification Ledger recording every scan from today's demo with its SHA-256 hash.

Now, is there a real backend powering all of this? Let me switch tabs for 30 seconds to http://127.0.0.1:8000/docs (30s). This is our live FastAPI OpenAPI interface. If I execute GET /api/v1/system/overview, you can see the frontend didn't fake those architecture descriptions—FastAPI is dynamically serving all model metadata, weights provenance, and benchmark results live." """)

    # =========================================================================
    # SLIDE 7: 10 REAL VS 10 FAKE HELD-OUT BENCHMARK CHART
    # =========================================================================
    s7 = prs.slides.add_slide(blank)
    bg_slide(s7)
    header(s7, "Empirical Results: 10 Real vs. 10 Fake Across All Modalities", "VERIFIED HELD-OUT EVALUATION (N = 80)", 7, "7:00 - 7:50")
    card(s7, Inches(0.65), Inches(1.32), Inches(7.95), Inches(5.6), border=VIOLET)
    add_pic_fit(s7, eval_chart_path, Inches(0.8), Inches(1.48), Inches(7.65), Inches(5.28))

    card(s7, Inches(8.8), Inches(1.32), Inches(3.88), Inches(5.6), "KEY QUANTITATIVE INSIGHTS", CYAN)
    bullets(s7, Inches(8.98), Inches(1.88), Inches(3.52), Inches(4.85), [
        "IMAGE (10R/10F): 95.0% Accuracy · 0.98 ROC-AUC (TP=10, TN=9, FP=1, FN=0).",
        "AUDIO (10R/10F): 85.0% Accuracy · 0.94 ROC-AUC across unseen ASVspoof A08-A18 spoofs.",
        "VIDEO ONLY (10R/10F): 60.0% Acc · 0.71 AUC (H.264 video compression triggers FP=6 on real DFD camera frames).",
        "AV FUSION (10R/10F): 80.0% Accuracy · 0.93 ROC-AUC! Pairing acoustic + temporal streams cuts false alarms from 6 down to 2.",
        "Proves mathematically why multimodal fusion outperforms unimodal video detection."
    ], size=11, color=WHITE, gap=9)
    notes(s7, """[7:00 - 7:50] SLIDE 7 - 10v10 HELD-OUT RESULTS
"Switching back to our slides, here are the exact confusion-verified benchmark numbers across all 80 held-out clips in our 10-Real vs 10-Fake suite:
Image reaches 95% accuracy and 0.98 ROC-AUC. Audio reaches 85% accuracy and 0.94 ROC-AUC against completely unseen voice cloning attacks.
Look closely at the honest comparison between Video Only and AV Fusion: when heavy social-media-style video compression degrades camera interview frames, visual-only Video accuracy drops to 60% due to 6 false positives. But when Multimodal Fusion blends visual, temporal motion, and voice verification together, ROC-AUC jumps right back up to 0.93 and accuracy climbs +20 percentage points to 80%! That empirically validates our entire multimodal thesis." """)

    # =========================================================================
    # SLIDE 8: ABLATIONS & GENERALIZATION (GENAI + AUDIO + LATENCY)
    # =========================================================================
    s8 = prs.slides.add_slide(blank)
    bg_slide(s8)
    header(s8, "Cross-Generator & Unseen Neural Vocoder Generalization", "ZERO IDENTITY OR SEED LEAKAGE", 8, "7:50 - 8:40")

    card(s8, Inches(0.65), Inches(1.32), Inches(5.9), Inches(4.25), "GENAI COHORT ACCURACY (96.8% TEST AUC)", VIOLET)
    add_pic_fit(s8, FIG_DIR / "fig_v2_genai_benchmarks.png", Inches(0.8), Inches(1.75), Inches(5.6), Inches(3.68))

    card(s8, Inches(6.75), Inches(1.32), Inches(5.9), Inches(4.25), "UNSEEN ASVSPOOF VOCODERS (5.4% EER · 98.2% AUC)", CYAN)
    add_pic_fit(s8, FIG_DIR / "fig_v2_audio_unseen_attacks.png", Inches(6.9), Inches(1.75), Inches(5.6), Inches(3.68))

    card(s8, Inches(0.65), Inches(5.75), Inches(12.0), Inches(1.2), "CPU LATENCY ENGINEERING & SOURCE-DISJOINT RIGOR", EMERALD)
    bullets(s8, Inches(0.85), Inches(6.18), Inches(11.6), Inches(0.75), [
        "Sequential cap.grab() frame decoding & threadpool execution cut CPU inference from ~18.1s to ~6.55s (Fusion) and ~0.87s (Image) while preserving 98.44% FF++ Video AUC & 100% unseen Midjourney video detection."
    ], size=11, color=WHITE, gap=2)
    notes(s8, """[7:50 - 8:40] SLIDE 8 - GENERALIZATION & ABLATIONS
"Beyond the 80-clip live suite, larger held-out cohorts prove generalization without dataset leakage:
On the left, our dual-scale GenAI detector achieves 0.968 ROC-AUC across unseen FLUX, Midjourney v6, OpenAI GPT Image, SD 2.1, and SDXL portraits—and resists JPEG Q85 re-compression.
On the right, across 390 unseen ASVspoof LA attacks spanning A07 through A19 neural vocoders, blending our Log-Mel CNN with supervised Wav2Vec 2.0 drives Equal Error Rate down from 14.1% to just 5.4% with 98.2% ROC-AUC.
Meanwhile, CPU engineering reduced image scan latency to under 1 second and full multimodal fusion latency by nearly 3x." """)

    # =========================================================================
    # SLIDE 9: TESTING RIGOR, ETHICS & DEEPFAKE-EVAL-2024 STATUS
    # =========================================================================
    s9 = prs.slides.add_slide(blank)
    bg_slide(s9)
    header(s9, "Verification Rigor, Honest Limitations & Ethical Governance", "CREDIBILITY BUILT ON HONESTY", 9, "8:40 - 9:20")

    card(s9, Inches(0.65), Inches(1.38), Inches(5.85), Inches(5.5), "SOFTWARE & BENCHMARK GOVERNANCE", EMERALD)
    bullets(s9, Inches(0.85), Inches(1.92), Inches(5.45), Inches(4.7), [
        "21/21 Automated Tests Passing (pytest backend/tests -v) verifying FastAPI schemas, 80-sample manifest, dual-evidence keys, and inference contracts.",
        "TypeScript & Vite Production Build Verified (tsc -b && vite build -> 0 errors).",
        "Transparent External Benchmark Readiness (Deepfake-Eval-2024): Verified gating on Hugging Face (HTTP 200 metadata; HTTP 403 awaiting repo author approval). Built CC-BY-SA-4.0 evaluation-only runner eval_deepfake2024.py without credential leakage or gate bypass."
    ], size=11.5, color=WHITE, gap=10)

    card(s9, Inches(6.75), Inches(1.38), Inches(5.9), Inches(5.5), "HONEST LIMITATIONS & SAFEGUARDS", AMBER)
    bullets(s9, Inches(6.95), Inches(1.92), Inches(5.5), Inches(4.7), [
        "Heavy H.264 Social Compression: Single-stream Video shows higher false positives (FP=6/10 on compressed clips) — mitigated via Audio-Visual Fusion.",
        "Acoustic Domain Shift: Silent clips gracefully re-normalize Fusion weights to 50/50 Visual/Temporal without crashing.",
        "No Automated Accusation: Calibrated uncertainty buffer [0.44, 0.56] labels borderline cases INCONCLUSIVE for human examiner review.",
        "Chain-of-Custody Decision Support: SHA-256 digests ensure bitstream integrity."
    ], size=11.5, color=WHITE, gap=10)
    notes(s9, """[8:40 - 9:20] SLIDE 9 - RIGOR, LIMITATIONS & ETHICS (THIS WINS TRUST)
"Nothing impresses technical evaluators more than intellectual honesty about failure modes and compliance.
First, automated software quality: all 21 backend pytest integration checks and our strict TypeScript production build pass cleanly.
Second, regarding Deepfake-Eval-2024: we probed Hugging Face properly—our token authenticates repository metadata, while gated media currently returns HTTP 403 awaiting manual author review. Rather than bypassing access controls or faking results, our UI transparently reports 'awaiting author approval' while keeping a strict CC-BY-SA-4.0 evaluation-only runner ready.
Third, we disclose real limitations—heavy video compression hurts single-stream video specificity, which multimodal fusion mitigates, and borderline scores between 44% and 56% trigger INCONCLUSIVE human review." """)

    # =========================================================================
    # SLIDE 10: CONCLUSION & Q&A DEFENSE CHEAT SHEET
    # =========================================================================
    s10 = prs.slides.add_slide(blank)
    bg_slide(s10)
    header(s10, "Conclusion & High-Impact Q&A Readiness", "CLOSING & Q&A FLEX", 10, "9:20 - 10:00")

    card(s10, Inches(0.65), Inches(1.38), Inches(5.85), Inches(5.5), "SUMMARY OF ACHIEVEMENTS", CYAN)
    bullets(s10, Inches(0.85), Inches(1.92), Inches(5.45), Inches(4.7), [
        "Built unified Image, Audio, Video, and AV Fusion detection running locally on CPU with zero third-party cloud uploads.",
        "Pioneered Dual Authentic + Fake Technical Evidence paired with Plain-English reasoning for every single prediction.",
        "Validated end-to-end across 80 held-out 10R/10F samples (95% Image, 85% Audio, 80% / 0.93 AUC Fusion).",
        "Delivered scrollable React 19 UI + decoupled FastAPI overview + 21/21 passing pytest suite."
    ], size=11.5, color=WHITE, gap=11)

    card(s10, Inches(6.75), Inches(1.38), Inches(5.9), Inches(5.5), "LIKELY PANEL QUESTIONS (READY ANSWERS)", MAGENTA)
    bullets(s10, Inches(6.95), Inches(1.92), Inches(5.5), Inches(4.7), [
        "Q: 'Why does Fusion beat Video-Only (80% vs 60%)?'\n   Compression degrades pixel texture, while audio harmonics & temporal motion break the tie.",
        "Q: 'What if an attacker uploads a deepfake video with no audio?'\n   ffprobe detects missing audio cleanly and re-normalizes 35/35/30 -> 50/50 Visual/Temporal.",
        "Q: 'Why not hardcode model names inside frontend UI cards?'\n   Clean API decoupling lets analysts read model specs dynamically from /api/v1/system/overview without cluttering forensic inspection."
    ], size=11, color=WHITE, gap=10)

    notes(s10, """[9:20 - 10:00] SLIDE 10 - CONCLUSION & Q&A
"In summary, VeriSight AI proves that trustworthy synthetic media defense does not require opaque black-box APIs or expensive GPU clusters. By unifying dual-sided technical evidence, plain-English explanations, calibrated multimodal fusion, and local SHA-256 chain-of-custody into one fast platform, we bridge machine learning accuracy with real human accountability.

Thank you—I am happy to answer your questions or inspect any specific file live in the browser." """)

    docs_out = PROJECT_ROOT / "docs" / "VeriSight_AI_10Min_Demo_Pitch.pptx"
    docs_out.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(docs_out))
    print(f"GENERATED_CHART={eval_chart_path}")
    print(f"GENERATED_PPT_DOCS={docs_out}")


if __name__ == "__main__":
    build_deck()
