r"""
One-Command Public Cloud Deployment to Hugging Face Spaces (Free 16 GB RAM CPU Docker).

Usage (PowerShell):
  $env:HF_TOKEN = "<your_huggingface_write_token>"
  .\.venv\Scripts\python.exe deploy_hf_space.py
"""

from __future__ import annotations

import os
import sys
import getpass
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent


def ensure_huggingface_hub():
    try:
        from huggingface_hub import HfApi
        return HfApi
    except ImportError:
        print("[*] huggingface_hub not installed in current Python; installing cleanly...")
        import subprocess
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-q", "huggingface_hub>=0.25"])
        from huggingface_hub import HfApi
        return HfApi


def build_space_readme() -> str:
    return """---
title: VeriSight AI
emoji: "🛡️"
colorFrom: indigo
colorTo: cyan
sdk: docker
app_port: 7860
pinned: false
license: mit
short_description: Explainable Multimodal Deepfake & GenAI Forensics (Dual Real/Fake Proof)
---

# VeriSight AI — Explainable Multimodal Forensics

Public Docker deployment serving the multi-tab **Image, Voice/Audio, Temporal Video & Audio-Visual Fusion** forensic platform with dual Authentic vs. Fake evidence, plain-English conclusions, and held-out 10-Real vs. 10-Fake verification suite.
"""


def main():
    token = (os.getenv("HF_TOKEN") or "").strip()
    if not token:
        token = getpass.getpass("Enter your Hugging Face WRITE token (hf_...): ").strip()
    if not token:
        raise SystemExit("ERROR: HF_TOKEN is required.")

    HfApi = ensure_huggingface_hub()
    api = HfApi(token=token)

    me = api.whoami()
    username = me["name"]
    role = (me.get("auth") or {}).get("accessToken", {}).get("role", "unknown")
    print(f"[*] Authenticated as Hugging Face user: {username} (token role: {role})")
    if role == "read":
        raise SystemExit(
            "ERROR: This token only has 'read' permission. Generate a Hugging Face token with 'write' role at https://huggingface.co/settings/tokens and retry."
        )

    space_name = os.getenv("HF_SPACE_NAME", "VeriSight-AI").strip()
    repo_id = f"{username}/{space_name}"
    print(f"[*] Creating / ensuring Docker Space: https://huggingface.co/spaces/{repo_id}")
    api.create_repo(
        repo_id=repo_id,
        repo_type="space",
        space_sdk="docker",
        exist_ok=True,
        private=False,
    )

    # Write temporary HF Space YAML README into memory/upload without altering GitHub README.md
    tmp_readme = PROJECT_ROOT / ".hf_space_README.md"
    tmp_readme.write_text(build_space_readme(), encoding="utf-8")
    try:
        print("[*] Uploading Space YAML README...")
        api.upload_file(
            path_or_fileobj=str(tmp_readme),
            path_in_repo="README.md",
            repo_id=repo_id,
            repo_type="space",
            commit_message="chore(space): configure Docker Space SDK metadata (port 7860)",
        )
    finally:
        tmp_readme.unlink(missing_ok=True)

    allow_patterns = [
        "Dockerfile",
        "requirements-docker.txt",
        ".dockerignore",
        "backend/**",
        "configs/**",
        "dataset_manager/**",
        "frontend/**",
        "models/**",
        "data/eval_bank/**",
        "demo_samples/**",
    ]
    ignore_patterns = [
        "**/.venv/**",
        "**/node_modules/**",
        "**/__pycache__/**",
        "**/.pytest_cache/**",
        "models/**/cache/**",
        "frontend/dist/**",
        "**/*.pyc",
    ]

    print("[*] Uploading application source, model weights, demo samples & held-out suite...")
    api.upload_folder(
        folder_path=str(PROJECT_ROOT),
        repo_id=repo_id,
        repo_type="space",
        allow_patterns=allow_patterns,
        ignore_patterns=ignore_patterns,
        commit_message="deploy: VeriSight AI v2.4 multi-tab multimodal forensics container",
    )

    slug = space_name.lower().replace("_", "-")
    user_slug = username.lower().replace("_", "-")
    print("\n" + "=" * 72)
    print(f"Space Repo URL : https://huggingface.co/spaces/{repo_id}")
    print(f"Public App URL : https://{user_slug}-{slug}.hf.space")
    print("Note: Hugging Face is building your Docker image (~3-5 min). Check build logs at the Space Repo URL.")
    print("=" * 72)


if __name__ == "__main__":
    main()
