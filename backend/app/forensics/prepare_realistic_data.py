"""
Download & Prepare Balanced Realistic Real vs AI-Generated Multimodal Dataset
===========================================================================
Pulls compact, balanced, non-restricted open slices from HuggingFace Datasets Viewer API
and combines them with clean local media provenance tracking into `data/realistic_eval/`,
maintaining strict source separation between Train / Validation / Held-Out Unseen Test.
"""

from __future__ import annotations

import json
import random
import shutil
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import requests
from PIL import Image

PROJECT_ROOT = Path(__file__).resolve().parents[3]
OUT_DIR = PROJECT_ROOT / "data" / "realistic_eval"


def _download_image(url: str, dest: Path, max_dim: int = 1280) -> bool:
    if dest.exists() and dest.stat().st_size > 2048:
        return True
    try:
        r = requests.get(url, timeout=15)
        if not r.ok or len(r.content) < 1024:
            return False
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(r.content)
        with Image.open(dest) as im:
            im.verify()
        return True
    except Exception:
        if dest.exists():
            dest.unlink(missing_ok=True)
        return False


def _download_file(url: str, dest: Path) -> bool:
    if dest.exists() and dest.stat().st_size > 10000:
        return True
    try:
        r = requests.get(url, timeout=30)
        if not r.ok or len(r.content) < 5000:
            return False
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(r.content)
        return True
    except Exception:
        if dest.exists():
            dest.unlink(missing_ok=True)
        return False


def fetch_hf_rows(dataset: str, split: str, offset: int, length: int) -> list[dict]:
    items = []
    pos = offset
    remaining = length
    while remaining > 0:
        chunk = min(remaining, 100)
        r = requests.get(
            "https://datasets-server.huggingface.co/rows",
            params={"dataset": dataset, "config": "default", "split": split, "offset": pos, "length": chunk},
            timeout=20,
        )
        if not r.ok:
            break
        rows = r.json().get("rows", [])
        if not rows:
            break
        items.extend(rows)
        pos += len(rows)
        remaining -= len(rows)
    return items


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    img_dir = OUT_DIR / "images"
    vid_dir = OUT_DIR / "videos"
    manifest = {"images": [], "videos": []}

    jobs = []

    def queue_img(url: str, rel: str, label: int, generator: str, domain: str, split_hint: str):
        dest = img_dir / rel
        jobs.append((url, dest, {"path": str(dest), "label": label, "generator": generator, "domain": domain, "split_hint": split_hint}))

    print("1. Querying HuggingFace realistic datasets metadata...", flush=True)
    # A. Authentic high-res human faces (FFHQ 1024x1024)
    ffhq_rows = fetch_hf_rows("marcosv/ffhq-dataset", "train", 0, 120)
    for i, rw in enumerate(ffhq_rows):
        src = (rw.get("row", {}).get("image") or {}).get("src")
        if src:
            split = "train" if i < 80 else ("val" if i < 100 else "test")
            queue_img(src, f"real_ffhq/{i:04d}.jpg", 0, "FFHQ_Real_Camera", "portrait", split)

    # B. Authentic diverse photos (Flickr30k + OpenImages-v7 real camera scenes)
    flickr_rows = fetch_hf_rows("lmms-lab-encoder/flickr30k", "test", 0, 100)
    for i, rw in enumerate(flickr_rows):
        src = (rw.get("row", {}).get("image") or {}).get("src")
        if src:
            split = "train" if i < 65 else ("val" if i < 80 else "test")
            queue_img(src, f"real_flickr/{i:04d}.jpg", 0, "Flickr30k_Real", "general", split)

    oi_rows = fetch_hf_rows("bitmind/open-images-v7", "validation", 0, 90)
    for i, rw in enumerate(oi_rows):
        src = (rw.get("row", {}).get("image") or {}).get("src")
        if src:
            split = "train" if i < 60 else ("val" if i < 75 else "test")
            queue_img(src, f"real_openimages/{i:04d}.jpg", 0, "OpenImages_Real", "general", split)

    # C. Midjourney v6 photorealistic AI (Photoroom/midjourney-v6-recap)
    mj_rows = fetch_hf_rows("Photoroom/midjourney-v6-recap", "train", 0, 140)
    for i, rw in enumerate(mj_rows):
        src = (rw.get("row", {}).get("image") or {}).get("src")
        if src:
            split = "train" if i < 95 else ("val" if i < 115 else "test")
            queue_img(src, f"ai_midjourney_v6/{i:04d}.jpg", 1, "Midjourney_v6", "general", split)

    # D. SDXL 1.0 & SD 2.1 Diffusion (elsaEU/ELSA_D3 validation)
    elsa_rows = fetch_hf_rows("elsaEU/ELSA_D3", "validation", 0, 80)
    for i, rw in enumerate(elsa_rows):
        row = rw.get("row", {})
        split = "train" if i < 52 else ("val" if i < 65 else "test")
        # gen3 is SDXL 1.0, gen2 is SD 2.1
        src3 = (row.get("image_gen3") or {}).get("src")
        src2 = (row.get("image_gen2") or {}).get("src")
        if src3:
            queue_img(src3, f"ai_sdxl/{i:04d}.jpg", 1, "SDXL_1.0", "general", split)
        if src2 and i % 2 == 0:
            queue_img(src2, f"ai_sd21/{i:04d}.jpg", 1, "SD_2.1", "general", split)

    # D2. Realistic AI Human Portraits (FLUX.1-dev & T2I High-Quality Portraits) to prevent portrait-vs-FFHQ bias
    flux_rows = fetch_hf_rows("bitmind/celeb-a-hq___FLUX.1-dev_training_faces", "train", 0, 75)
    for i, rw in enumerate(flux_rows):
        src = (rw.get("row", {}).get("image") or {}).get("src")
        if src:
            split = "train" if i < 50 else ("val" if i < 62 else "test")
            queue_img(src, f"ai_flux_faces/{i:04d}.jpg", 1, "FLUX_1_dev_Portrait", "portrait", split)

    t2i_rows = fetch_hf_rows("bitmind/SyntheticFacesHighQuality-T2I", "train", 0, 75)
    for i, rw in enumerate(t2i_rows):
        src = (rw.get("row", {}).get("image") or {}).get("src")
        if src:
            split = "train" if i < 50 else ("val" if i < 62 else "test")
            queue_img(src, f"ai_t2i_portraits/{i:04d}.jpg", 1, "T2I_HighQuality_Portrait", "portrait", split)

    # E. JamieWithofs Real & Fake Faces (train + test splits)
    jw_fake = fetch_hf_rows("JamieWithofs/Deepfake-and-real-images", "validation", 0, 70)
    for i, rw in enumerate(jw_fake):
        src = (rw.get("row", {}).get("image") or {}).get("src")
        if src:
            queue_img(src, f"ai_stylegan_val/{i:04d}.jpg", 1, "JamieWithofs_Fake", "face", "train" if i < 50 else "val")
    jw_real = fetch_hf_rows("JamieWithofs/Deepfake-and-real-images", "validation", 25000, 70)
    for i, rw in enumerate(jw_real):
        src = (rw.get("row", {}).get("image") or {}).get("src")
        if src:
            queue_img(src, f"real_jw_val/{i:04d}.jpg", 0, "JamieWithofs_Real", "face", "train" if i < 50 else "val")

    # Separate unseen test slice from JamieWithofs 'test' split
    jw_test_fake = fetch_hf_rows("JamieWithofs/Deepfake-and-real-images", "test", 0, 30)
    for i, rw in enumerate(jw_test_fake):
        src = (rw.get("row", {}).get("image") or {}).get("src")
        if src:
            queue_img(src, f"ai_stylegan_test/{i:04d}.jpg", 1, "JamieWithofs_Fake_Test", "face", "test")
    jw_test_real = fetch_hf_rows("JamieWithofs/Deepfake-and-real-images", "test", 7000, 30)
    for i, rw in enumerate(jw_test_real):
        src = (rw.get("row", {}).get("image") or {}).get("src")
        if src:
            queue_img(src, f"real_jw_test/{i:04d}.jpg", 0, "JamieWithofs_Real_Test", "face", "test")

    print(f"2. Downloading {len(jobs)} HuggingFace images with 12 threads...", flush=True)
    with ThreadPoolExecutor(max_workers=12) as pool:
        results = list(pool.map(lambda j: _download_image(j[0], j[1]), jobs))

    for ok, (_, _, meta) in zip(results, jobs):
        if ok:
            manifest["images"].append(meta)

    # F. Local Infinix real EXIF photos (split cleanly: train vs unseen held-out test!)
    dl = Path(r"C:\Users\DELL\Downloads")
    exif_real = []
    for p in sorted(dl.iterdir()):
        if p.is_file() and p.suffix.lower() in {".jpg", ".jpeg"} and (p.name.startswith("IMG-") or p.name.startswith("IMG_")):
            try:
                with Image.open(p) as im:
                    ex = im.getexif()
                    if ex and (ex.get(271) or ex.get(272)):
                        exif_real.append(p)
            except Exception:
                pass
    for i, p in enumerate(exif_real):
        split = "train" if i < 20 else ("val" if i < 26 else "test")
        manifest["images"].append({"path": str(p), "label": 0, "generator": "Infinix_Real_Camera", "domain": "camera_photo", "split_hint": split})

    demo_real = PROJECT_ROOT / "demo_samples" / "01_Authentic_Human_Face.jpeg"
    if demo_real.exists():
        manifest["images"].append({"path": str(demo_real), "label": 0, "generator": "Demo_Authentic_Portrait", "domain": "portrait", "split_hint": "test"})

    # G. Local OpenAI ChatGPT / GPT-Image realistic renders (keep unseen held-out test slice including AI_InstaInfluencer.png!)
    gpt_imgs = sorted([p for p in dl.iterdir() if p.is_file() and p.name.lower().startswith("chatgpt image")])
    for i, p in enumerate(gpt_imgs):
        split = "train" if i < 12 else ("val" if i < 16 else "test")
        manifest["images"].append({"path": str(p), "label": 1, "generator": "OpenAI_GPT_Image", "domain": "genai_png", "split_hint": split})

    ai_influencer = Path(r"C:\Users\DELL\Desktop\VeriSight_Demo_Samples\AI_InstaInfluencer.png")
    if ai_influencer.exists():
        manifest["images"].append({"path": str(ai_influencer), "label": 1, "generator": "OpenAI_GPT_Image_Unseen", "domain": "portrait", "split_hint": "test"})

    # H. Deepfake Video Dataset (angads24/deepfake-video: Google/Jigsaw DFD Real vs Fake)
    dfd_fake = fetch_hf_rows("angads24/deepfake-video", "train", 0, 8)
    dfd_real = fetch_hf_rows("angads24/deepfake-video", "train", 200, 8)
    vid_jobs = []
    for i, rw in enumerate(dfd_fake):
        src = (rw.get("row", {}).get("video") or {}).get("src")
        if src:
            dest = vid_dir / "dfd_fake" / f"dfd_fake_{i:02d}.mp4"
            vid_jobs.append((src, dest, {"path": str(dest), "label": 1, "category": "FACIAL_DEEPFAKE", "source": "Google_DFD_Fake"}))
    for i, rw in enumerate(dfd_real):
        src = (rw.get("row", {}).get("video") or {}).get("src")
        if src:
            dest = vid_dir / "dfd_real" / f"dfd_real_{i:02d}.mp4"
            vid_jobs.append((src, dest, {"path": str(dest), "label": 0, "category": "AUTHENTIC_REAL", "source": "Google_DFD_Real"}))

    print(f"3. Downloading {len(vid_jobs)} DFD real/deepfake videos...", flush=True)
    with ThreadPoolExecutor(max_workers=6) as pool:
        v_ok = list(pool.map(lambda j: _download_file(j[0], j[1]), vid_jobs))
    for ok, (_, _, meta) in zip(v_ok, vid_jobs):
        if ok:
            manifest["videos"].append(meta)

    # Also register local Midjourney AI videos (held-out realistic AI video evaluation!)
    mj_vids = sorted([p for p in dl.iterdir() if p.is_file() and p.suffix.lower() == ".mp4" and p.name.startswith("social_")])
    for p in mj_vids:
        manifest["videos"].append({"path": str(p), "label": 1, "category": "AI_GENERATED", "source": "Midjourney_Video"})

    man_path = OUT_DIR / "manifest.json"
    man_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"Saved realistic dataset manifest -> {man_path}", flush=True)
    print(f"Images total: {len(manifest['images'])} (real={sum(1 for x in manifest['images'] if x['label']==0)}, ai={sum(1 for x in manifest['images'] if x['label']==1)})", flush=True)
    print(f"Videos total: {len(manifest['videos'])}", flush=True)


if __name__ == "__main__":
    main()
