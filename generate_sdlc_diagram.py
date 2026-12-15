"""
Generates high-resolution dark-cybersecurity SDLC and End-to-End Runtime Workflow
diagrams for GitHub README documentation and project deliverables.
"""

from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

FIG_DIR = Path(__file__).resolve().parent / "docs" / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)


def _draw_box(ax, x, y, w, h, title, lines, edge="#38BDF8", fill="#0F172A", title_bg="#16223D", title_fg="#F8FAFC"):
    outer = FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.012,rounding_size=0.022",
        linewidth=1.8, edgecolor=edge, facecolor=fill, zorder=3
    )
    ax.add_patch(outer)

    hdr_h = min(0.055, h * 0.28)
    hdr = FancyBboxPatch(
        (x, y + h - hdr_h), w, hdr_h,
        boxstyle="round,pad=0.012,rounding_size=0.020",
        linewidth=0, facecolor=title_bg, zorder=4
    )
    ax.add_patch(hdr)

    ax.text(
        x + w / 2, y + h - hdr_h / 2 + 0.002, title,
        ha="center", va="center", fontsize=10.0, fontweight="bold",
        color=title_fg, zorder=5, family="DejaVu Sans"
    )
    body = "\n".join(lines)
    ax.text(
        x + 0.012, y + h - hdr_h - 0.018, body,
        ha="left", va="top", fontsize=8.3, color="#CBD5E1",
        linespacing=1.34, zorder=5, family="DejaVu Sans"
    )


def _arrow(ax, x1, y1, x2, y2, color="#38BDF8", rad=0.0, lw=2.0, style="-|>"):
    arr = FancyArrowPatch(
        (x1, y1), (x2, y2),
        connectionstyle=f"arc3,rad={rad}",
        arrowstyle=f"{style},head_length=7,head_width=4.5",
        linewidth=lw, color=color, zorder=6
    )
    ax.add_patch(arr)


def generate_sdlc_diagram():
    fig, ax = plt.subplots(figsize=(14.5, 8.2), dpi=220)
    fig.patch.set_facecolor("#070B17")
    ax.set_facecolor("#070B17")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    ax.text(
        0.5, 0.955,
        "VeriSight AI — Agile-Iterative Software Development Life Cycle (SDLC)",
        ha="center", va="center", fontsize=16.5, fontweight="bold", color="#F8FAFC"
    )
    ax.text(
        0.5, 0.918,
        "Six-Phase Engineering Lifecycle Balancing Model Generalization, Explainable Dual Evidence & Privacy-First Deployment",
        ha="center", va="center", fontsize=10.5, color="#94A3B8"
    )

    # Top Row (Phases 1 -> 2 -> 3)
    _draw_box(
        ax, 0.03, 0.56, 0.285, 0.28,
        "PHASE 1 · REQUIREMENTS & THREAT MODELING",
        [
            "• Separate deepfakes vs. generative synthesis",
            "• Eliminate black-box confidence-only outputs",
            "• Design local-first CPU latency & privacy bounds",
            "• Specify 4 decision classes + Inconclusive buffer"
        ],
        edge="#38BDF8", title_bg="#0F294A", title_fg="#38BDF8"
    )
    _draw_box(
        ax, 0.357, 0.56, 0.285, 0.28,
        "PHASE 2 · SOURCE-DISJOINT DATA CURATION",
        [
            "• FaceForensics++ identity-clustered splits",
            "• GenAI JPEG Q70–94 anti-shortcut aug.",
            "• ASVspoof 2019 LA + WaveFake unseen speech",
            "• Held-out 80-clip (10R/10F x 4) eval bank"
        ],
        edge="#A855F7", title_bg="#231644", title_fg="#C4B5FD"
    )
    _draw_box(
        ax, 0.684, 0.56, 0.285, 0.28,
        "PHASE 3 · NEURAL & PHYSICS MODELING",
        [
            "• Vision: EfficientNet-B0 + 2570-d + 2D Hann FFT",
            "• Audio: Log-Mel CNN (45%) + Wav2Vec2 (55%)",
            "• Video: 16-Frame Face-ROI BiLSTM + EAR/MAR",
            "• Fusion: Adaptive 35/35/30 & 50/50 silent guard"
        ],
        edge="#EC4899", title_bg="#3A1532", title_fg="#F472B6"
    )

    # Bottom Row (Phases 6 <- 5 <- 4)
    _draw_box(
        ax, 0.684, 0.14, 0.285, 0.28,
        "PHASE 4 · API & MULTI-TAB UI BUILD",
        [
            "• FastAPI non-blocking threadpool + SHA-256",
            "• Parallel real_evidence[] & fake_evidence[]",
            "• Plain-English layman conclusion builder",
            "• React 19 + Three.js 7-tab full-width workbench"
        ],
        edge="#10B981", title_bg="#0C3128", title_fg="#34D399"
    )
    _draw_box(
        ax, 0.357, 0.14, 0.285, 0.28,
        "PHASE 5 · VERIFICATION & CALIBRATION",
        [
            "• 21/21 backend pytest integration contracts",
            "• TypeScript + Vite bundle & headless UI audit",
            "• 80-clip validation: 95% Img | 85% Aud | 80% Fus",
            "• Root-cause spectral & compression tuning"
        ],
        edge="#F59E0B", title_bg="#3A260B", title_fg="#FBBF24"
    )
    _draw_box(
        ax, 0.03, 0.14, 0.285, 0.28,
        "PHASE 6 · DEPLOYMENT & GOVERNANCE",
        [
            "• Single-port static SPA + ASGI Docker image",
            "• Zero credential leakage; ethical CC-BY-SA audit",
            "• Downloadable JSON custody report generation",
            "• Versioned GitHub docs, 40p report & 10-slide demo"
        ],
        edge="#38BDF8", title_bg="#0F294A", title_fg="#38BDF8"
    )

    # Forward arrows around loop
    _arrow(ax, 0.328, 0.70, 0.344, 0.70, color="#38BDF8", lw=2.3)
    _arrow(ax, 0.655, 0.70, 0.671, 0.70, color="#A855F7", lw=2.3)
    _arrow(ax, 0.826, 0.545, 0.826, 0.435, color="#EC4899", lw=2.3)
    _arrow(ax, 0.671, 0.28, 0.655, 0.28, color="#10B981", lw=2.3)
    _arrow(ax, 0.344, 0.28, 0.328, 0.28, color="#F59E0B", lw=2.3)
    _arrow(ax, 0.172, 0.435, 0.172, 0.545, color="#38BDF8", lw=2.0)

    # Center iterative feedback badge
    center = FancyBboxPatch(
        (0.365, 0.455), 0.27, 0.072,
        boxstyle="round,pad=0.008,rounding_size=0.018",
        linewidth=1.2, edgecolor="#475569", facecolor="#111827", zorder=3
    )
    ax.add_patch(center)
    ax.text(
        0.50, 0.491,
        "Iterative Error Analysis & Calibration Feedback Loop\n(Compression Resiliency · Spectral Guard · UI Clarity)",
        ha="center", va="center", fontsize=8.5, fontweight="bold", color="#E2E8F0", zorder=4
    )
    _arrow(ax, 0.49, 0.435, 0.49, 0.448, color="#94A3B8", lw=1.4)
    _arrow(ax, 0.49, 0.535, 0.49, 0.548, color="#94A3B8", lw=1.4)

    ax.text(
        0.5, 0.045,
        "Chanakya University Capstone Engineering Lifecycle · VeriSight AI v2.4 (FastAPI + PyTorch + React 19 + Three.js)",
        ha="center", va="center", fontsize=9.0, color="#64748B"
    )

    out = FIG_DIR / "fig_sdlc_lifecycle.png"
    plt.tight_layout(pad=0.25)
    plt.savefig(out, facecolor=fig.get_facecolor())
    plt.close(fig)
    print(f"SAVED={out} ({out.stat().st_size} bytes)")


def generate_runtime_workflow():
    fig, ax = plt.subplots(figsize=(14.5, 8.5), dpi=220)
    fig.patch.set_facecolor("#070B17")
    ax.set_facecolor("#070B17")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    ax.text(
        0.5, 0.958,
        "VeriSight AI — End-to-End Runtime Forensic Verification Workflow",
        ha="center", va="center", fontsize=16.5, fontweight="bold", color="#F8FAFC"
    )
    ax.text(
        0.5, 0.922,
        "From Multi-Tab Media Upload & SHA-256 Digest to Parallel Authentic vs. Fake Proof & Plain-English Conclusion",
        ha="center", va="center", fontsize=10.3, color="#94A3B8"
    )

    # Row 1: Client -> Ingest
    _draw_box(
        ax, 0.04, 0.74, 0.42, 0.13,
        "1. MULTI-TAB CLIENT INTERFACE (React 19 + Three.js)",
        [
            "• Dedicated Tabs: Overview | Image | Audio | Video | Fusion | 10v10 | How It Works",
            "• Full-width media dropzone, 1-click demos, Grad-CAM & 3D Mel visualizer"
        ],
        edge="#38BDF8", title_bg="#0F294A", title_fg="#38BDF8"
    )
    _draw_box(
        ax, 0.54, 0.74, 0.42, 0.13,
        "2. PRE-FLIGHT GATEWAY & SHA-256 INGEST (FastAPI)",
        [
            "• Extension allowlist & 200 MB upload guard + immediate SHA-256 hashing",
            "• Non-blocking async threadpool execution; dynamic /api/v1/system/overview"
        ],
        edge="#A855F7", title_bg="#231644", title_fg="#C4B5FD"
    )
    _arrow(ax, 0.472, 0.805, 0.528, 0.805, color="#38BDF8", lw=2.3)

    # Row 2: Four Specialist Streams
    streams = [
        (0.04, "IMAGE CHANNEL", "#38BDF8", "#0F294A", [
            "• 1.45x Haar Face-ROI crop",
            "• EfficientNet-B0 + 2570-d GenAI",
            "• 2D Hann-FFT slope & SRM",
            "• Layer-4 Grad-CAM saliency"
        ]),
        (0.28, "AUDIO CHANNEL", "#A855F7", "#231644", [
            "• 16 kHz mono standardization",
            "• Log-Mel 2D-CNN (45% weight)",
            "• Wav2Vec 2.0 Head (55% wt)",
            "• >4 kHz vocoder cutoff telemetry"
        ]),
        (0.52, "VIDEO CHANNEL", "#EC4899", "#3A1532", [
            "• Sequential cap.grab() decode",
            "• 16-frame Face-ROI BiLSTM",
            "• Keyframe GenAI diffusion scan",
            "• Consecutive lighting coherence"
        ]),
        (0.76, "AV FUSION CHANNEL", "#10B981", "#0C3128", [
            "• ffprobe audio stream probe",
            "• Weighted 35% Vis / 35% Temp",
            "  + 30% Audio (or 50/50 silent)",
            "• Catches cloned dubs on real clip"
        ]),
    ]
    for sx, st, col, tbg, lines in streams:
        _draw_box(ax, sx, 0.455, 0.20, 0.21, st, lines, edge=col, title_bg=tbg, title_fg=col)
        _arrow(ax, 0.75, 0.728, sx + 0.10, 0.678, color=col, lw=1.8)

    # Row 3: Dual Evidence + Boundary
    _draw_box(
        ax, 0.04, 0.215, 0.29, 0.165,
        "3A. AUTHENTIC PROOF BUILDER",
        [
            "• Collects 1/f lens slope, shot-noise",
            "  kurtosis, vocal formants & coherence",
            "• Always shown on Emerald Left Card"
        ],
        edge="#10B981", title_bg="#0C3128", title_fg="#34D399"
    )
    _draw_box(
        ax, 0.355, 0.215, 0.29, 0.165,
        "3B. SYNTHETIC PROOF BUILDER",
        [
            "• Isolates FFT excess (>0.72), vocoder",
            "  nulls, face warp & temporal jitter",
            "• Always shown on Magenta Right Card"
        ],
        edge="#EC4899", title_bg="#3A1532", title_fg="#F472B6"
    )
    _draw_box(
        ax, 0.67, 0.215, 0.29, 0.165,
        "3C. BOUNDARY & CATEGORY ROUTING",
        [
            "• Composite <= 0.44 -> AUTHENTIC_REAL",
            "• Composite in [0.44, 0.56] -> INCONCLUSIVE",
            "• >= 0.56 -> FACIAL_DEEPFAKE / AI_GEN"
        ],
        edge="#F59E0B", title_bg="#3A260B", title_fg="#FBBF24"
    )
    for sx in (0.14, 0.38, 0.62, 0.86):
        _arrow(ax, sx, 0.442, sx, 0.392, color="#94A3B8", lw=1.8)

    # Row 4: Plain-English + Custody
    _draw_box(
        ax, 0.04, 0.045, 0.92, 0.11,
        "4. HUMAN-READABLE EXPLANATION & CRYPTOGRAPHIC CHAIN-OF-CUSTODY OUTPUT",
        [
            "• Technical Decision Basis formula -> Plain-English Layman Conclusion citing measured Real vs. Fake values -> Full-Width Heatmap / 3D Mesh / Timeline -> JSON Certificate + SHA-256 Seal"
        ],
        edge="#38BDF8", fill="#0B1325", title_bg="#0F294A", title_fg="#38BDF8"
    )
    _arrow(ax, 0.185, 0.203, 0.185, 0.167, color="#10B981", lw=2.0)
    _arrow(ax, 0.50, 0.203, 0.50, 0.167, color="#EC4899", lw=2.0)
    _arrow(ax, 0.815, 0.203, 0.815, 0.167, color="#F59E0B", lw=2.0)

    out = FIG_DIR / "fig_runtime_workflow.png"
    plt.tight_layout(pad=0.25)
    plt.savefig(out, facecolor=fig.get_facecolor())
    plt.close(fig)
    print(f"SAVED={out} ({out.stat().st_size} bytes)")


if __name__ == "__main__":
    generate_sdlc_diagram()
    generate_runtime_workflow()
