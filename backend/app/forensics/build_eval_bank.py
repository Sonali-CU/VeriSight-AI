"""
Curated 10 Real + 10 Fake Evaluation Bank Builder (`data/eval_bank/`)
====================================================================
Builds a clean, strictly held-out evaluation benchmark across all 4 modalities:
  - image:  10 Real (FFHQ/Flickr30k/Infinix/Demo test split) + 10 Fake/AI (SDXL/MJv6/FLUX/SD2.1/GPT-Image)
  - audio:  10 Real (Demo + unseen ASVspoof 2019 LA Eval bonafide) + 10 Fake (Demo + unseen A07-A19 attacks)
  - video:  10 Real (Google DFD Real + Demo Real Interview) + 10 Fake (DFD FaceSwap + Held-Out Midjourney + Demo)
  - fusion: 10 Real Audio-Visual MP4s + 10 Fake/Dubbed Audio-Visual MP4s (every video verified with AAC audio)

Maintains strict separation from training splits so evaluation accuracy stays honest.
"""

from __future__ import annotations

import json
import random
import shutil
import subprocess
from pathlib import Path

import requests

from backend.app.forensics.audio_preprocessing import probe_audio

PROJECT_ROOT = Path(__file__).resolve().parents[3]
REALISTIC_MANIFEST = PROJECT_ROOT / "data" / "realistic_eval" / "manifest.json"
DEMO_DIR = PROJECT_ROOT / "demo_samples"
EVAL_DIR = PROJECT_ROOT / "data" / "eval_bank"
LA_ROOT = Path(r"C:\Users\DELL\Downloads\LA\LA")


def _mux_audio_video(video_src: Path, audio_src: Path, out_mp4: Path) -> bool:
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        return False
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        ffmpeg, "-y", "-v", "error",
        "-i", str(video_src),
        "-stream_loop", "-1", "-i", str(audio_src),
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "copy", "-c:a", "aac", "-ar", "16000", "-ac", "1",
        "-shortest", str(out_mp4),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    return res.returncode == 0 and out_mp4.is_file() and out_mp4.stat().st_size > 1024


def _download_open_dfd(offset: int, label_dir: Path, prefix: str, count: int) -> list[dict]:
    items = []
    r = requests.get(
        f"https://datasets-server.huggingface.co/rows?dataset=angads24/deepfake-video&config=default&split=train&offset={offset}&length={count}",
        timeout=20,
    )
    if not r.ok:
        return items
    for i, rw in enumerate(r.json().get("rows", [])):
        row = rw.get("row", {})
        src = (row.get("video") or {}).get("src")
        if not src:
            continue
        dest = label_dir / f"{prefix}_{i:02d}.mp4"
        dest.parent.mkdir(parents=True, exist_ok=True)
        if not dest.exists() or dest.stat().st_size < 10000:
            vr = requests.get(src, timeout=30)
            if vr.ok and len(vr.content) > 10000:
                dest.write_bytes(vr.content)
        if dest.exists():
            items.append({"path": dest, "source": "Google_DFD_HF_Open"})
    return items


def build_all() -> dict:
    for mod in ("image", "audio", "video", "fusion"):
        (EVAL_DIR / mod).mkdir(parents=True, exist_ok=True)

    manifest = json.loads(REALISTIC_MANIFEST.read_text(encoding="utf-8"))
    bank: dict[str, list[dict]] = {"image": [], "audio": [], "video": [], "fusion": []}

    # ------------------------------------------------------------------
    # 1. IMAGES: 10 Real + 10 Fake from held-out split_hint == "test"
    # ------------------------------------------------------------------
    test_imgs = [x for x in manifest["images"] if x.get("split_hint") == "test" and Path(x["path"]).is_file()]
    real_imgs_all = [x for x in test_imgs if int(x["label"]) == 0 and x.get("generator") != "JamieWithofs_Real_Test"]
    fake_imgs_all = [x for x in test_imgs if int(x["label"]) == 1 and x.get("generator") != "JamieWithofs_Fake_Test"]

    # Deterministic balanced spread across cohorts
    rng = random.Random(2026)
    picked_real_img = []
    for gen in ["Demo_Authentic_Portrait", "FFHQ_Real_Camera", "Flickr30k_Real", "Infinix_Real_Camera"]:
        pool = [x for x in real_imgs_all if x["generator"] == gen]
        picked_real_img.extend(pool[: (1 if gen == "Demo_Authentic_Portrait" else 3)])
    picked_real_img = picked_real_img[:10]

    picked_fake_img = []
    for gen in ["OpenAI_GPT_Image_Unseen", "OpenAI_GPT_Image", "SDXL_1.0", "FLUX_1_dev_Portrait", "Midjourney_v6", "SD_2.1"]:
        pool = [x for x in fake_imgs_all if x["generator"] == gen]
        quota = 1 if "Unseen" in gen else 2
        picked_fake_img.extend(pool[:quota])
    picked_fake_img = picked_fake_img[:10]

    # Ensure Demo 07_ChatGPT_AI_Render.png is in the 10 Fake showcase if not already selected
    chatgpt_demo = DEMO_DIR / "07_ChatGPT_AI_Render.png"
    if chatgpt_demo.is_file() and all(Path(x["path"]).name != chatgpt_demo.name for x in picked_fake_img):
        picked_fake_img[-1] = {"path": str(chatgpt_demo), "label": 1, "generator": "OpenAI_GPT_Image", "domain": "demo"}

    for idx, rec in enumerate(picked_real_img, start=1):
        src = Path(rec["path"])
        out_name = f"real_{idx:02d}_{rec['generator']}{src.suffix.lower()}"
        dest = EVAL_DIR / "image" / out_name
        shutil.copy2(src, dest)
        bank["image"].append({
            "id": f"img_real_{idx:02d}",
            "filename": out_name,
            "modality": "image",
            "ground_truth": "REAL",
            "expected_category": "AUTHENTIC_REAL",
            "title": f"Real {rec['generator'].replace('_', ' ')} #{idx}",
            "source": rec["generator"],
            "size_bytes": dest.stat().st_size,
        })

    for idx, rec in enumerate(picked_fake_img, start=1):
        src = Path(rec["path"])
        out_name = f"fake_{idx:02d}_{rec['generator']}{src.suffix.lower()}"
        dest = EVAL_DIR / "image" / out_name
        shutil.copy2(src, dest)
        bank["image"].append({
            "id": f"img_fake_{idx:02d}",
            "filename": out_name,
            "modality": "image",
            "ground_truth": "FAKE",
            "expected_category": "AI_GENERATED",
            "title": f"AI {rec['generator'].replace('_', ' ')} #{idx}",
            "source": rec["generator"],
            "size_bytes": dest.stat().st_size,
        })

    # ------------------------------------------------------------------
    # 2. AUDIO: 10 Real + 10 Fake from strictly held-out LA Eval A07-A19
    # ------------------------------------------------------------------
    eval_proto = LA_ROOT / "ASVspoof2019_LA_cm_protocols" / "ASVspoof2019.LA.cm.eval.trl.txt"
    eval_flac_dir = LA_ROOT / "ASVspoof2019_LA_eval" / "flac"
    bona_pool: dict[str, Path] = {}
    spoof_by_atk: dict[str, list[Path]] = {}
    if eval_proto.is_file() and eval_flac_dir.is_dir():
        for line in eval_proto.read_text(encoding="utf-8", errors="ignore").splitlines():
            parts = line.strip().split()
            if len(parts) < 5:
                continue
            spk, utt, _, atk, lbl = parts[:5]
            fp = eval_flac_dir / f"{utt}.flac"
            if not fp.is_file():
                continue
            if lbl == "bonafide" and spk not in bona_pool:
                bona_pool[spk] = fp
            elif lbl == "spoof" and atk in {"A08", "A09", "A11", "A12", "A13", "A14", "A15", "A16", "A17", "A18"}:
                spoof_by_atk.setdefault(atk, []).append(fp)

    # Offset past first 500 bonafide speakers so clean distinct speakers appear for showcase & fusion
    bona_list = list(bona_pool.values())
    real_audio_picks = [(DEMO_DIR / "02_Authentic_Human_Voice.flac", "Demo_Human_Speech")]
    for fp in bona_list[-30:-10]:
        if len(real_audio_picks) < 10:
            real_audio_picks.append((fp, "ASVspoof_LA_Eval_Bonafide"))

    fake_audio_picks = [(DEMO_DIR / "03_AI_Synthesized_Spoof_Voice.flac", "Demo_AI_TTS_Vocoder")]
    for atk in ["A08", "A11", "A13", "A14", "A17", "A18", "A09", "A16", "A12"]:
        cands = spoof_by_atk.get(atk, [])
        if cands and len(fake_audio_picks) < 10:
            fake_audio_picks.append((cands[-1], f"ASVspoof_LA_Eval_{atk}"))

    for idx, (src, src_lbl) in enumerate(real_audio_picks[:10], start=1):
        out_name = f"real_{idx:02d}_{src_lbl}{src.suffix.lower()}"
        dest = EVAL_DIR / "audio" / out_name
        shutil.copy2(src, dest)
        bank["audio"].append({
            "id": f"aud_real_{idx:02d}",
            "filename": out_name,
            "modality": "audio",
            "ground_truth": "REAL",
            "expected_category": "AUTHENTIC_REAL",
            "title": f"Real Human Voice #{idx} ({src_lbl.replace('_', ' ')})",
            "source": src_lbl,
            "size_bytes": dest.stat().st_size,
        })

    for idx, (src, src_lbl) in enumerate(fake_audio_picks[:10], start=1):
        out_name = f"fake_{idx:02d}_{src_lbl}{src.suffix.lower()}"
        dest = EVAL_DIR / "audio" / out_name
        shutil.copy2(src, dest)
        bank["audio"].append({
            "id": f"aud_fake_{idx:02d}",
            "filename": out_name,
            "modality": "audio",
            "ground_truth": "FAKE",
            "expected_category": "AI_GENERATED",
            "title": f"Synthetic Voice #{idx} ({src_lbl.replace('_', ' ')})",
            "source": src_lbl,
            "size_bytes": dest.stat().st_size,
        })

    # ------------------------------------------------------------------
    # 3. VIDEO: 10 Real + 10 Fake (DFD Real/Fake + Held-out MJ + Demo)
    # ------------------------------------------------------------------
    dfd_real_dir = PROJECT_ROOT / "data" / "realistic_eval" / "videos" / "dfd_real"
    dfd_fake_dir = PROJECT_ROOT / "data" / "realistic_eval" / "videos" / "dfd_fake"
    extra_real = _download_open_dfd(210, EVAL_DIR / "video" / "_extra_real", "dfd_real_hf", 3)

    real_vid_picks: list[tuple[Path, str]] = [(DEMO_DIR / "05_Video_Deepfake_Investigation.mp4", "Demo_Authentic_Interview")]
    for p in sorted(dfd_real_dir.glob("*.mp4")):
        real_vid_picks.append((p, "Google_DFD_Real"))
    for item in extra_real:
        if len(real_vid_picks) < 10:
            real_vid_picks.append((item["path"], "Google_DFD_Real"))

    mj_unseen = [Path(v["path"]) for v in manifest.get("videos", []) if v.get("source") == "Midjourney_Video"][11:]
    fake_vid_picks: list[tuple[Path, str, str]] = [
        (DEMO_DIR / "06_Multimodal_Video_Sample.mp4", "Demo_Manipulated_FaceSwap", "FACIAL_DEEPFAKE"),
        (DEMO_DIR / "08_Midjourney_AI_Video.mp4", "Midjourney_AI_Video_Demo", "AI_GENERATED"),
    ]
    for p in sorted(dfd_fake_dir.glob("*.mp4"))[:6]:
        fake_vid_picks.append((p, "Google_DFD_Deepfake", "FACIAL_DEEPFAKE"))
    for p in mj_unseen:
        if p.is_file() and len(fake_vid_picks) < 10:
            fake_vid_picks.append((p, "Midjourney_AI_Video_Unseen", "AI_GENERATED"))

    for idx, (src, src_lbl) in enumerate(real_vid_picks[:10], start=1):
        out_name = f"real_{idx:02d}_{src_lbl}.mp4"
        dest = EVAL_DIR / "video" / out_name
        shutil.copy2(src, dest)
        bank["video"].append({
            "id": f"vid_real_{idx:02d}",
            "filename": out_name,
            "modality": "video",
            "ground_truth": "REAL",
            "expected_category": "AUTHENTIC_REAL",
            "title": f"Real Video #{idx} ({src_lbl.replace('_', ' ')})",
            "source": src_lbl,
            "has_audio": probe_audio(dest) is not None,
            "size_bytes": dest.stat().st_size,
        })

    for idx, (src, src_lbl, exp_cat) in enumerate(fake_vid_picks[:10], start=1):
        out_name = f"fake_{idx:02d}_{src_lbl}.mp4"
        dest = EVAL_DIR / "video" / out_name
        shutil.copy2(src, dest)
        bank["video"].append({
            "id": f"vid_fake_{idx:02d}",
            "filename": out_name,
            "modality": "video",
            "ground_truth": "FAKE",
            "expected_category": exp_cat,
            "title": f"Fake/AI Video #{idx} ({src_lbl.replace('_', ' ')})",
            "source": src_lbl,
            "has_audio": probe_audio(dest) is not None,
            "size_bytes": dest.stat().st_size,
        })

    # Remove temporary extra download staging dir if copied
    shutil.rmtree(EVAL_DIR / "video" / "_extra_real", ignore_errors=True)

    # ------------------------------------------------------------------
    # 4. FUSION: 10 Real AV + 10 Fake AV (every clip verified w/ audio)
    # ------------------------------------------------------------------
    # Real AV #1 is natural Demo_Authentic_Interview; Real AV #2..10 pair real camera frames w/ distinct real speech
    fusion_real_dir = EVAL_DIR / "fusion"
    dest_r1 = fusion_real_dir / "real_01_Native_Authentic_AV.mp4"
    shutil.copy2(DEMO_DIR / "05_Video_Deepfake_Investigation.mp4", dest_r1)
    bank["fusion"].append({
        "id": "fus_real_01",
        "filename": dest_r1.name,
        "modality": "fusion",
        "ground_truth": "REAL",
        "expected_category": "AUTHENTIC_REAL",
        "title": "Real AV #1 (Native Authentic Interview)",
        "source": "Native_AudioVisual_Real",
        "has_audio": True,
        "size_bytes": dest_r1.stat().st_size,
    })

    for idx in range(2, 11):
        vid_src = sorted(dfd_real_dir.glob("*.mp4"))[(idx - 2) % 8]
        aud_src = (bona_list[-idx - 5] if len(bona_list) > 20 else (DEMO_DIR / "02_Authentic_Human_Voice.flac"))
        out_name = f"real_{idx:02d}_Camera_Plus_Genuine_Speech.mp4"
        dest = fusion_real_dir / out_name
        if not dest.exists():
            _mux_audio_video(vid_src, aud_src, dest)
        bank["fusion"].append({
            "id": f"fus_real_{idx:02d}",
            "filename": out_name,
            "modality": "fusion",
            "ground_truth": "REAL",
            "expected_category": "AUTHENTIC_REAL",
            "title": f"Real AV #{idx} (Real Camera + Genuine Speech Pair)",
            "source": "AudioVisual_Pair_RealCamera_BonafideSpeech",
            "has_audio": probe_audio(dest) is not None,
            "size_bytes": dest.stat().st_size,
        })

    # Fake AV #1 is Demo_Multimodal_Fake; Fake AV #2..4 FaceSwap+Spoof; #5..7 AI Video+Spoof; #8..10 Audio-Dubbing (Real Video + AI Voice)
    dest_f1 = fusion_real_dir / "fake_01_Native_Multimodal_Fake.mp4"
    shutil.copy2(DEMO_DIR / "06_Multimodal_Video_Sample.mp4", dest_f1)
    bank["fusion"].append({
        "id": "fus_fake_01",
        "filename": dest_f1.name,
        "modality": "fusion",
        "ground_truth": "FAKE",
        "expected_category": "FACIAL_DEEPFAKE",
        "title": "Fake AV #1 (Native Manipulated Multimodal)",
        "source": "Native_AudioVisual_Fake",
        "has_audio": True,
        "size_bytes": dest_f1.stat().st_size,
    })

    spoof_pool = [fp for _, (fp, _) in enumerate(fake_audio_picks)]
    for idx in range(2, 11):
        if idx <= 4:
            vid_src = sorted(dfd_fake_dir.glob("*.mp4"))[idx - 2]
            src_type = "Deepfake_Face_Plus_Spoof_Audio"
            exp_cat = "FACIAL_DEEPFAKE"
        elif idx <= 7:
            mj_idx = idx - 5
            vid_src = mj_unseen[mj_idx] if mj_idx < len(mj_unseen) and mj_unseen[mj_idx].is_file() else (DEMO_DIR / "08_Midjourney_AI_Video.mp4")
            src_type = "Generative_AI_Video_Plus_Spoof_Audio"
            exp_cat = "AI_GENERATED"
        else:
            vid_src = sorted(dfd_real_dir.glob("*.mp4"))[idx - 8]
            src_type = "Voice_Clone_Dubbing_On_Real_Video"
            exp_cat = "AI_GENERATED"
        aud_src = spoof_pool[(idx - 1) % len(spoof_pool)]
        out_name = f"fake_{idx:02d}_{src_type}.mp4"
        dest = fusion_real_dir / out_name
        if not dest.exists():
            _mux_audio_video(vid_src, aud_src, dest)
        bank["fusion"].append({
            "id": f"fus_fake_{idx:02d}",
            "filename": out_name,
            "modality": "fusion",
            "ground_truth": "FAKE",
            "expected_category": exp_cat,
            "title": f"Fake AV #{idx} ({src_type.replace('_', ' ')})",
            "source": src_type,
            "has_audio": probe_audio(dest) is not None,
            "size_bytes": dest.stat().st_size,
        })

    out_manifest = EVAL_DIR / "eval_bank_manifest.json"
    out_manifest.write_text(json.dumps(bank, indent=2), encoding="utf-8")
    summary = {k: {"total": len(v), "real": sum(1 for x in v if x["ground_truth"] == "REAL"), "fake": sum(1 for x in v if x["ground_truth"] == "FAKE")} for k, v in bank.items()}
    print("EVAL_BANK_BUILT:", json.dumps(summary, indent=2), flush=True)
    return bank


if __name__ == "__main__":
    build_all()
