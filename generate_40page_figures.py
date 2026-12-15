"""
Generates verified publication-grade diagrams and empirical charts for the
40-page VeriSight AI v2.3 project report from saved benchmark JSON/CSV files.
"""

import csv
import json
from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parent
FIG_DIR = PROJECT_ROOT / "docs" / "figures"
EVAL_RESULTS = PROJECT_ROOT / "models" / "eval_bank_results.json"
AUDIO_HIST_CSV = PROJECT_ROOT / "models" / "audio" / "audio_training_history.csv"


def plot_dual_evidence_lifecycle() -> Path:
    out = FIG_DIR / "fig_doc_dual_evidence_flow.png"
    fig, ax = plt.subplots(figsize=(11.5, 6.2), dpi=240)
    fig.patch.set_facecolor("#FFFFFF")
    ax.set_facecolor("#FFFFFF")
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")

    ax.text(
        50, 95.5,
        "VeriSight AI v2.3 — Dual-Evidence Explainability & Decoupled API Lifecycle",
        ha="center", va="center", fontsize=14, fontweight="bold", color="#0F172A",
    )
    ax.text(
        50, 91.2,
        "Parallel Evaluation of Authentic Physical Signatures & Manipulation Anomalies Prior to Plain-English Translation",
        ha="center", va="center", fontsize=9.5, color="#475569",
    )

    def box(x, y, w, h, title, body, edge="#1D4ED8", fill="#EFF6FF", tcol="#1E3A8A"):
        rect = mpatches.FancyBboxPatch(
            (x, y), w, h, boxstyle="round,pad=0.6,rounding_size=1.4",
            linewidth=1.6, edgecolor=edge, facecolor=fill, zorder=2
        )
        ax.add_patch(rect)
        ax.text(x + w / 2, y + h - 3.2, title, ha="center", va="top", fontsize=9.2, fontweight="bold", color=tcol, zorder=3)
        ax.text(x + w / 2, y + h / 2 - 1.5, body, ha="center", va="center", fontsize=7.8, color="#334155", linespacing=1.35, zorder=3)

    def arrow(x1, y1, x2, y2, col="#475569"):
        ax.annotate("", xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle="-|>", color=col, lw=1.6))

    # Row 1: Ingestion & Pre-Flight Integrity
    box(4, 71, 26, 15, "1. Scrollable React 19 Client", "Sections: #overview, #analyze,\n#evaluation (10R/10F), #how-it-works\nZero hardcoded ML names in UI", "#0284C7", "#F0F9FF", "#0369A1")
    box(37, 71, 26, 15, "2. FastAPI Gateway & Custody", "Extension allowlist + 200MB cap\nImmediate SHA-256 bitstream hash\nrun_in_threadpool() CPU offload", "#1D4ED8", "#EFF6FF", "#1E3A8A")
    box(70, 71, 26, 15, "3. GET /api/v1/system/overview", "Serves live pipeline stages, model\nprovenance, 10v10 results &\nDeepfake-Eval-2024 403 status", "#7C3AED", "#F5F3FF", "#5B21B6")

    arrow(30.6, 78.5, 36.4, 78.5, "#0284C7")
    arrow(69.4, 78.5, 63.6, 78.5, "#7C3AED")

    # Row 2: Specialist Inference Detectors
    box(4, 46, 21, 16, "Visual Specialist", "FF++ EfficientNet-B0 ROI\nDual-Scale GenAI (2570-d)\n2D Hann FFT + 3x3 SRM", "#0F766E", "#F0FDFA", "#115E59")
    box(27.8, 46, 21, 16, "Audio Hybrid", "64-Band Log-Mel CNN (45%)\nWav2Vec 2.0 Head (55%)\n>4kHz & Smoothness Check", "#0369A1", "#F0F9FF", "#0C4A6E")
    box(51.5, 46, 21, 16, "Video Temporal", "16-Frame Face-ROI BiLSTM\n8-Frame Sequential grab()\nMediaPipe EAR/MAR Offline", "#9333EA", "#FAF5FF", "#6B21A8")
    box(75.2, 46, 21, 16, "AV Late Fusion", "35% Vis / 35% Temp / 30% Aud\nffprobe Silent Renorm 50/50\nSafety Zone [0.44, 0.56]", "#B45309", "#FFFBEB", "#92400E")

    for bx in (14.5, 38.3, 62.0, 85.7):
        arrow(50, 70.4, bx, 62.7, "#1D4ED8")

    # Row 3: Dual Evidence Partitioning (explainability.py)
    box(6, 23, 41, 15, "4A. real_evidence[] (Authentic Signals)", "Populated whenever physical invariants hold:\n1/f FFT decay slope, CMOS kurtosis, unbroken voice\nformants, temporal frame coherence", "#059669", "#ECFDF5", "#047857")
    box(53, 23, 41, 15, "4B. fake_evidence[] (Manipulation Signals)", "Populated whenever synthetic risk signals fire:\nGenAI upsampling spikes, high-band excess > 0.72,\nvocoder phase voids, FaceSwap boundary warp", "#DB2777", "#FDF2F8", "#9D174D")

    arrow(35, 45.3, 26.5, 38.8, "#059669")
    arrow(65, 45.3, 73.5, 38.8, "#DB2777")

    # Row 4: Synthesis + Layman Proof
    box(10, 4, 80, 12.5, "5. Technical Decision Basis  ->  Plain-English Layman Conclusion  ->  SHA-256 JSON Audit",
        "technical_explanation combines exact measured stats -> layman_explanation explains verdict in plain words\n"
        "citing observed numbers -> UI displays Dual Columns FIRST, Plain-English Conclusion SECOND, plus Visual Overlay & Receipt",
        "#0F172A", "#F8FAFC", "#0F172A")

    arrow(26.5, 22.3, 40, 17.2, "#059669")
    arrow(73.5, 22.3, 60, 17.2, "#DB2777")

    plt.tight_layout()
    plt.savefig(out, facecolor="#FFFFFF", bbox_inches="tight")
    plt.close(fig)
    return out


def plot_confusion_matrices() -> Path:
    out = FIG_DIR / "fig_doc_confusion_matrices_80.png"
    data = json.loads(EVAL_RESULTS.read_text(encoding="utf-8"))["modalities"]
    keys = [("image", "Image (10R / 10F)"), ("audio", "Audio (10R / 10F)"), ("video", "Video Only (10R / 10F)"), ("fusion", "AV Fusion (10R / 10F)")]

    fig, axes = plt.subplots(1, 4, figsize=(12.2, 3.35), dpi=230)
    fig.patch.set_facecolor("#FFFFFF")
    for ax, (k, title) in zip(axes, keys):
        m = data[k]
        cm = m["confusion"]
        mat = np.array([[cm["tn"], cm["fp"]], [cm["fn"], cm["tp"]]])
        im = ax.imshow(mat, cmap="Blues", vmin=0, vmax=10)
        ax.set_xticks([0, 1])
        ax.set_yticks([0, 1])
        ax.set_xticklabels(["Pred REAL", "Pred FAKE"], fontsize=8.2, fontweight="bold")
        ax.set_yticklabels(["True REAL", "True FAKE"], fontsize=8.2, fontweight="bold")
        ax.set_title(f"{title}\nAcc: {m['accuracy']*100:.1f}% | AUC: {m['roc_auc']:.2f}", fontsize=9.5, fontweight="bold", color="#0F172A", pad=8)

        tags = [["TN", "FP"], ["FN", "TP"]]
        for r in range(2):
            for c in range(2):
                val = mat[r, c]
                col = "#FFFFFF" if val >= 6 else "#0F172A"
                ax.text(c, r, f"{tags[r][c]}\n{val}", ha="center", va="center", color=col, fontsize=10, fontweight="bold")

    plt.suptitle("Confusion Matrices Across All 80 Held-Out Evaluation Samples (models/eval_bank_results.json)", fontsize=11.5, fontweight="bold", color="#0F172A", y=1.03)
    plt.tight_layout()
    plt.savefig(out, facecolor="#FFFFFF", bbox_inches="tight")
    plt.close(fig)
    return out


def plot_score_separation() -> Path:
    out = FIG_DIR / "fig_doc_score_separation_80.png"
    data = json.loads(EVAL_RESULTS.read_text(encoding="utf-8"))["modalities"]
    keys = [("image", "Image"), ("audio", "Audio"), ("video", "Video Only"), ("fusion", "AV Fusion")]

    fig, axes = plt.subplots(1, 4, figsize=(12.2, 4.1), dpi=230, sharey=True)
    fig.patch.set_facecolor("#FFFFFF")
    rng = np.random.default_rng(42)

    for ax, (k, label) in zip(axes, keys):
        samples = data[k]["samples"]
        reals = [s["fake_score"] for s in samples if s["ground_truth"] == "REAL"]
        fakes = [s["fake_score"] for s in samples if s["ground_truth"] == "FAKE"]

        ax.axhspan(0.44, 0.56, color="#FEF3C7", alpha=0.85, zorder=1, label="Inconclusive [0.44, 0.56]")
        ax.axhline(0.50, color="#B45309", linestyle="--", linewidth=1.2, zorder=2)

        xr = rng.normal(0.0, 0.06, size=len(reals))
        xf = 1.0 + rng.normal(0.0, 0.06, size=len(fakes))
        ax.scatter(xr, reals, color="#059669", s=42, alpha=0.88, edgecolors="#064E3B", linewidth=0.6, zorder=3, label="Ground Truth REAL (n=10)")
        ax.scatter(xf, fakes, color="#DB2777", s=42, alpha=0.88, edgecolors="#831843", linewidth=0.6, zorder=3, label="Ground Truth FAKE (n=10)")

        ax.set_xticks([0, 1])
        ax.set_xticklabels(["Real\n(n=10)", "Fake/AI\n(n=10)"], fontsize=8.8, fontweight="bold")
        ax.set_xlim(-0.45, 1.45)
        ax.set_ylim(-0.04, 1.06)
        ax.set_title(f"{label}\nAUC={data[k]['roc_auc']:.2f}", fontsize=10, fontweight="bold", color="#0F172A")
        ax.grid(axis="y", linestyle=":", alpha=0.5, zorder=0)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

    axes[0].set_ylabel("Predicted Synthetic / Spoof Risk Score", fontsize=9.5, fontweight="bold", color="#0F172A")
    handles, lbls = axes[0].get_legend_handles_labels()
    fig.legend(handles, lbls, loc="upper center", bbox_to_anchor=(0.5, 1.02), ncol=3, fontsize=8.5, frameon=True)
    plt.suptitle("Held-Out Sample Score Distribution Across Modalities (n = 80)", fontsize=11.5, fontweight="bold", color="#0F172A", y=1.10)
    plt.tight_layout()
    plt.savefig(out, facecolor="#FFFFFF", bbox_inches="tight")
    plt.close(fig)
    return out


def plot_audio_training_history() -> Path:
    out = FIG_DIR / "fig_doc_audio_training_curves.png"
    epochs, tr_loss, dv_loss, dv_auc = [], [], [], []
    with AUDIO_HIST_CSV.open("r", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            epochs.append(int(row["epoch"]))
            tr_loss.append(float(row["train_loss"]))
            dv_loss.append(float(row["dev_loss"]))
            dv_auc.append(float(row["dev_auc"]) * 100.0)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.2, 3.6), dpi=230)
    fig.patch.set_facecolor("#FFFFFF")

    ax1.plot(epochs, tr_loss, marker="o", lw=2, color="#1D4ED8", label="Train Cross-Entropy Loss")
    ax1.plot(epochs, dv_loss, marker="s", lw=2, color="#DC2626", label="ASVspoof LA Dev Loss")
    ax1.set_xticks(epochs)
    ax1.set_xlabel("Training Epoch", fontsize=9)
    ax1.set_ylabel("Loss", fontsize=9)
    ax1.set_title("AudioSpoofCNN Convergence (1,000 Train / 400 Dev)", fontsize=10, fontweight="bold")
    ax1.grid(True, linestyle="--", alpha=0.4)
    ax1.legend(fontsize=8.5)

    ax2.plot(epochs, dv_auc, marker="D", lw=2.2, color="#059669", label="Dev ROC-AUC (%)")
    for e, v in zip(epochs, dv_auc):
        ax2.text(e, v + 0.35, f"{v:.2f}%", ha="center", fontsize=8.2, fontweight="bold", color="#065F46")
    ax2.set_xticks(epochs)
    ax2.set_ylim(90, 99.4)
    ax2.set_xlabel("Training Epoch", fontsize=9)
    ax2.set_ylabel("ROC-AUC (%)", fontsize=9)
    ax2.set_title("Dev ROC-AUC Progression (Final: 96.60%)", fontsize=10, fontweight="bold")
    ax2.grid(True, linestyle="--", alpha=0.4)
    ax2.legend(fontsize=8.5, loc="lower right")

    plt.tight_layout()
    plt.savefig(out, facecolor="#FFFFFF", bbox_inches="tight")
    plt.close(fig)
    return out


if __name__ == "__main__":
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    for fn in [
        plot_dual_evidence_lifecycle,
        plot_confusion_matrices,
        plot_score_separation,
        plot_audio_training_history,
    ]:
        p = fn()
        print(f"SAVED_FIG={p} ({p.stat().st_size} bytes)")
