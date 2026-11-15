"""
Batch Preprocessing Pipeline for FaceForensics++ and ASVspoof 2019 LA.
Orchestrates parallel extraction of 224x224 facial crops and 64-band Log-Mel tensors,
and builds reproducible, leakage-free CSV manifests.
"""

from pathlib import Path
from typing import Optional, List, Dict, Any
import json
import time
import pandas as pd
from concurrent.futures import ThreadPoolExecutor, as_completed

from .face_cropper import FaceCropper
from .audio_preprocessor import AudioMelPreprocessor


def process_video_dataset(
    video_root: Path,
    output_crops_dir: Path,
    manifest_output_csv: Path,
    max_frames_per_video: int = 8,
    margin: float = 0.25,
    max_workers: int = 4
) -> pd.DataFrame:
    """
    Scans real and manipulated video sequences, extracts face crops,
    and generates an anti-leakage CSV manifest.

    Directory structure expected:
        video_root/
            original_sequences/.../videos/*.mp4  (Real)
            manipulated_sequences/.../videos/*.mp4 (Fake)
    """
    video_root = Path(video_root)
    output_crops_dir = Path(output_crops_dir)
    output_crops_dir.mkdir(parents=True, exist_ok=True)

    cropper = FaceCropper(target_size=(224, 224), margin=margin)

    # Discover videos
    real_videos = list(video_root.glob("original_sequences/**/videos/*.mp4"))
    fake_videos = list(video_root.glob("manipulated_sequences/**/videos/*.mp4"))

    # Fallback to direct mp4 search if hierarchy is flat
    if not real_videos and not fake_videos:
        all_mp4 = list(video_root.glob("**/*.mp4"))
        real_videos = [v for v in all_mp4 if "real" in v.stem.lower() or "orig" in str(v).lower()]
        fake_videos = [v for v in all_mp4 if v not in real_videos]

    print(f"[VIDEO PIPELINE] Discovered {len(real_videos)} real and {len(fake_videos)} fake videos.")

    video_tasks = []
    for v in real_videos:
        # Group ID: for original youtube videos, stem is the identity/video ID (e.g. "585")
        video_tasks.append({"path": v, "label": "real", "group_id": v.stem, "category": "real"})

    for v in fake_videos:
        # For FaceForensics deepfakes (e.g. "585_599"), primary source video is "585"
        group_id = v.stem.split("_")[0] if "_" in v.stem else v.stem
        video_tasks.append({"path": v, "label": "fake", "group_id": group_id, "category": "fake"})

    # Assign source-disjoint splits based on group_id (70% train, 15% val, 15% test)
    unique_groups = sorted(list(set(t["group_id"] for t in video_tasks)))
    n_groups = len(unique_groups)
    n_train = int(0.70 * n_groups)
    n_val = int(0.15 * n_groups)

    train_groups = set(unique_groups[:n_train])
    val_groups = set(unique_groups[n_train:n_train + n_val])
    test_groups = set(unique_groups[n_train + n_val:])

    manifest_rows = []

    def _process_single_video(task):
        v_path = task["path"]
        label = task["label"]
        group_id = task["group_id"]

        if group_id in train_groups:
            split = "train"
        elif group_id in val_groups:
            split = "val"
        else:
            split = "test"

        dest_folder = output_crops_dir / label / v_path.stem
        dest_folder.mkdir(parents=True, exist_ok=True)

        crops = cropper.process_video(v_path, max_frames=max_frames_per_video, output_dir=dest_folder)
        rows = []
        for c in crops:
            rows.append({
                "path": str(Path(c["crop_file"]).resolve()),
                "label": label,
                "group_id": group_id,
                "split": split,
                "dataset": "FaceForensics++",
                "video_stem": v_path.stem,
                "frame_index": c["frame_index"],
                "timestamp_seconds": c["timestamp_seconds"],
                "face_detected": c["metadata"]["face_detected"]
            })
        return rows

    print(f"[VIDEO PIPELINE] Processing {len(video_tasks)} videos using {max_workers} worker threads...")
    start_time = time.time()

    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = {executor.submit(_process_single_video, t): t for t in video_tasks}
        for future in as_completed(futures):
            try:
                rows = future.result()
                manifest_rows.extend(rows)
            except Exception as e:
                task = futures[future]
                print(f"[WARNING] Failed processing {task['path'].name}: {e}")

    df_manifest = pd.DataFrame(manifest_rows)
    manifest_output_csv.parent.mkdir(parents=True, exist_ok=True)
    df_manifest.to_csv(manifest_output_csv, index=False)

    elapsed = time.time() - start_time
    print(f"[VIDEO PIPELINE] Extracted {len(df_manifest)} face crops in {elapsed:.2f}s.")
    print(f"[VIDEO PIPELINE] Saved manifest to: {manifest_output_csv}")

    return df_manifest


def process_audio_dataset(
    audio_dir: Path,
    protocol_path: Path,
    output_mels_dir: Path,
    manifest_output_csv: Path,
    split_name: str = "train",
    max_samples: Optional[int] = None,
    save_png_sample_count: int = 20,
    max_workers: int = 4
) -> pd.DataFrame:
    """
    Parses ASVspoof 2019 LA protocol file, computes 64-band Log-Mel .npy arrays,
    and builds an audio manifest.
    """
    audio_dir = Path(audio_dir)
    output_mels_dir = Path(output_mels_dir)
    output_mels_dir.mkdir(parents=True, exist_ok=True)

    png_sample_dir = output_mels_dir.parent / "mel_spectrograms" / split_name
    png_sample_dir.mkdir(parents=True, exist_ok=True)

    processor = AudioMelPreprocessor(sample_rate=16000, duration_seconds=2.0)

    # Read protocol file: speaker_id, filename, system_id, attack_id, label
    proto = pd.read_csv(
        protocol_path,
        sep=r"\s+",
        header=None,
        names=["speaker_id", "filename", "system_id", "attack_id", "label"]
    )

    if max_samples:
        proto = proto.head(max_samples)

    print(f"[AUDIO PIPELINE] Loaded protocol: {len(proto)} items for split '{split_name}'.")

    manifest_rows = []
    start_time = time.time()
    processed_count = 0

    def _process_audio_item(idx, row):
        fn = str(row["filename"])
        # Support .flac or .wav
        flac_path = audio_dir / f"{fn}.flac"
        wav_path = audio_dir / f"{fn}.wav"
        src_path = flac_path if flac_path.is_file() else wav_path

        if not src_path.is_file():
            return None

        npy_dest = output_mels_dir / f"{fn}.npy"
        # Render a subset as PNGs for forensic visual validation
        png_dest = (png_sample_dir / f"{fn}.png") if idx < save_png_sample_count else None

        result = processor.process_file(src_path, output_npy_dir=output_mels_dir, output_png_dir=png_sample_dir if png_dest else None)

        return {
            "path": str(npy_dest.resolve()),
            "source_audio": str(src_path.resolve()),
            "filename": fn,
            "label": row["label"],
            "group_id": str(row["speaker_id"]),
            "system_id": str(row["system_id"]),
            "split": split_name,
            "dataset": "ASVspoof2019_LA",
            "logmel_shape": "64x201"
        }

    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = {executor.submit(_process_audio_item, idx, row): idx for idx, row in proto.iterrows()}
        for future in as_completed(futures):
            res = future.result()
            if res:
                manifest_rows.append(res)
                processed_count += 1
                if processed_count % 500 == 0:
                    print(f"[AUDIO PIPELINE] Processed {processed_count}/{len(proto)} audio files...")

    df_manifest = pd.DataFrame(manifest_rows)
    manifest_output_csv.parent.mkdir(parents=True, exist_ok=True)
    df_manifest.to_csv(manifest_output_csv, index=False)

    elapsed = time.time() - start_time
    print(f"[AUDIO PIPELINE] Extracted {len(df_manifest)} Log-Mel tensors in {elapsed:.2f}s.")
    print(f"[AUDIO PIPELINE] Saved manifest to: {manifest_output_csv}")

    return df_manifest
