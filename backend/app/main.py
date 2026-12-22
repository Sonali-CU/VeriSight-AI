from PIL import Image, UnidentifiedImageError
from io import BytesIO
import os
from pathlib import Path
from uuid import uuid4
import hashlib
import json
import traceback
import aiofiles
import soundfile as sf

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from starlette.concurrency import run_in_threadpool

from .config import UPLOAD_DIR, MAX_UPLOAD_MB, ALLOWED_EXTENSIONS, PROJECT_ROOT
from .model_registry import modality_status, read_registry
from .forensics.explainability import get_system_overview_payload

EVAL_DIR = PROJECT_ROOT / "data" / "eval_bank"
MANIFEST_PATH = EVAL_DIR / "eval_bank_manifest.json"
OUT_RESULTS = PROJECT_ROOT / "models" / "eval_bank_results.json"


def _tune_low_mem_threads():
    if os.getenv("VERISIGHT_LOW_MEM", "0") == "1":
        import torch
        torch.set_num_threads(1)


def _log_and_raise_prediction_error(modality: str, error: Exception):
    traceback.print_exc()
    raise HTTPException(
        status_code=500,
        detail=f"{modality} verification error ({type(error).__name__}): {error}",
    )


def _predict_image_lazy(image):
    _tune_low_mem_threads()
    from .inference.image_detector import predict_image
    return predict_image(image)


def _predict_audio_lazy(audio_bytes: bytes, filename: str):
    _tune_low_mem_threads()
    from .inference.audio_detector import predict_audio
    return predict_audio(audio_bytes, filename)


def _predict_video_lazy(video_bytes: bytes, filename: str, max_frames: int = 8):
    _tune_low_mem_threads()
    from .inference.video_detector import predict_video
    return predict_video(video_bytes, filename, max_frames=max_frames)


def _predict_temporal_video_lazy(video_path):
    _tune_low_mem_threads()
    from .inference.temporal_video_detector import predict_temporal_video
    return predict_temporal_video(video_path)


def _predict_fusion_lazy(video_path):
    _tune_low_mem_threads()
    from .inference.late_fusion import predict_fusion
    return predict_fusion(video_path)


app = FastAPI(
    title="VeriSight AI API",
    description=(
        "Multimodal cybersecurity deepfake forensic platform with image, "
        "frame-based video, temporal BiLSTM video, and CPU-compatible ASVspoof 2019 LA audio inference."
    ),
    version="2.2.0"
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "*"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/v1/status")
async def api_status():
    return {
        "status": "online",
        "service": "VeriSight AI Neural Forensic Gateway",
        "version": "2.2.0",
        "frontend": "http://localhost:8000",
        "api_documentation": "http://127.0.0.1:8000/docs",
        "health_check": "http://127.0.0.1:8000/health"
    }


@app.get("/health")
@app.get("/kaithhealth")
async def health():
    registry = read_registry()

    trained = any(
        v.get("status") == "trained"
        for v in registry.values()
    )

    return {
        "status": "ok",
        "service": "verisight-api",
        "model_status": (
            "models_active" if trained else "not_trained"
        ),
        "active_modalities": [
            k for k, v in registry.items() if v.get("status") == "trained"
        ]
    }


@app.get("/api/v1/models")
async def models():
    return {
        "models": [
            modality_status(m)
            for m in ("image", "video", "audio", "fusion")
        ]
    }


@app.get("/api/v1/audio/metrics")
async def audio_metrics():
    """Returns genuine ASVspoof 2019 LA training & evaluation metrics, confusion matrix, and history."""
    audio_dir = PROJECT_ROOT / "models" / "audio"
    metrics_path = audio_dir / "audio_dev_metrics.json"
    metadata_path = audio_dir / "verisight_audio_cnn_metadata.json"
    history_path = audio_dir / "audio_training_history.csv"

    if not metrics_path.is_file():
        raise HTTPException(
            status_code=404,
            detail="Audio model metrics not found. Train the model first."
        )

    metrics = json.loads(metrics_path.read_text(encoding="utf-8"))
    metadata = {}
    if metadata_path.is_file():
        metadata = json.loads(metadata_path.read_text(encoding="utf-8"))

    history = []
    if history_path.is_file():
        import pandas as pd
        history = pd.read_csv(history_path).to_dict(orient="records")

    return {
        "status": "success",
        "model_name": metadata.get("model_name", "VeriSight AI Audio Spoof CNN"),
        "dataset": metadata.get("dataset", "ASVspoof 2019 LA"),
        "architecture": metadata.get("architecture", "AudioSpoofCNN"),
        "metrics": metrics,
        "history": history,
        "limitations": metadata.get("limitations", [])
    }


@app.post("/api/v1/inspect")
async def inspect_media(file: UploadFile = File(...)):
    suffix = Path(file.filename or "").suffix.lower()

    if suffix not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=415,
            detail=f"Unsupported file extension: {suffix}. Allowed: {', '.join(sorted(ALLOWED_EXTENSIONS))}"
        )

    limit = MAX_UPLOAD_MB * 1024 * 1024
    token = uuid4().hex
    target = UPLOAD_DIR / f"{token}{suffix}"

    digest = hashlib.sha256()
    size = 0
    buffer = bytearray()

    try:
        async with aiofiles.open(target, "wb") as out:
            while chunk := await file.read(1024 * 1024):
                size += len(chunk)
                if size > limit:
                    raise HTTPException(
                        status_code=413,
                        detail=f"File exceeds {MAX_UPLOAD_MB} MB limit."
                    )
                digest.update(chunk)
                buffer.extend(chunk)
                await out.write(chunk)

        # Extract extra format-specific metadata
        meta = {}
        if suffix in {".wav", ".mp3", ".flac", ".ogg", ".m4a"}:
            try:
                info = sf.info(BytesIO(buffer))
                meta = {
                    "audio_format": info.format,
                    "audio_subtype": info.subtype,
                    "channels": info.channels,
                    "sample_rate": info.samplerate,
                    "duration_seconds": round(info.duration, 3)
                }
            except Exception:
                pass
        elif suffix in {".jpg", ".jpeg", ".png", ".webp"}:
            try:
                img = Image.open(BytesIO(buffer))
                meta = {
                    "image_dimensions": [img.width, img.height],
                    "image_format": img.format,
                    "color_mode": img.mode
                }
            except Exception:
                pass

        return {
            "status": "inspected",
            "filename": Path(file.filename or "upload").name,
            "bytes": size,
            "sha256": digest.hexdigest(),
            "metadata": meta,
            "prediction": None,
            "message": (
                "Inspection completed. Cryptographic hash verified. "
                "No authenticity prediction was made."
            ),
            "upload_id": token
        }

    except Exception:
        target.unlink(missing_ok=True)
        raise

    finally:
        await file.close()


@app.post("/api/v1/predict/audio")
async def predict_audio_endpoint(file: UploadFile = File(...)):
    """Direct dedicated endpoint for audio deepfake detection."""
    suffix = Path(file.filename or "").suffix.lower()
    audio_extensions = {".wav", ".mp3", ".flac", ".m4a", ".ogg"}

    if suffix not in audio_extensions:
        raise HTTPException(
            status_code=415,
            detail=f"Unsupported audio format: {suffix}. Supported: WAV, MP3, FLAC, M4A."
        )

    try:
        limit = MAX_UPLOAD_MB * 1024 * 1024
        contents = await file.read(limit + 1)

        if not contents:
            raise HTTPException(
                status_code=400,
                detail="Uploaded audio file is empty."
            )

        if len(contents) > limit:
            raise HTTPException(
                status_code=413,
                detail=f"File exceeds {MAX_UPLOAD_MB} MB limit."
            )

        result = await run_in_threadpool(
            _predict_audio_lazy,
            contents,
            Path(file.filename or "upload.wav").name,
        )

        return {
            "status": "success",
            "filename": Path(file.filename or "upload").name,
            "modality": "audio",
            "result": result
        }

    except HTTPException:
        raise
    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )
    except Exception as error:
        _log_and_raise_prediction_error("audio", error)
    finally:
        await file.close()


@app.post("/api/v1/predict/{modality}")
async def predict(
    modality: str,
    file: UploadFile = File(...)
):
    if modality not in {"image", "video", "audio", "fusion"}:
        raise HTTPException(
            status_code=404,
            detail=f"Unknown modality: {modality}."
        )

    suffix = Path(file.filename or "").suffix.lower()
    image_extensions = {".jpg", ".jpeg", ".png", ".webp"}
    video_extensions = {".mp4", ".mov", ".avi"}
    audio_extensions = {".wav", ".mp3", ".flac", ".m4a", ".ogg"}

    if modality == "image" and suffix not in image_extensions:
        raise HTTPException(
            status_code=415,
            detail=f"Unsupported image format: {suffix}. Supported: JPG, JPEG, PNG, WEBP."
        )

    if (modality in {"video", "fusion"}) and suffix not in video_extensions:
        raise HTTPException(
            status_code=415,
            detail=f"Unsupported video/fusion format: {suffix}. Supported: MP4, MOV, AVI."
        )

    if modality == "audio" and suffix not in audio_extensions:
        raise HTTPException(
            status_code=415,
            detail=f"Unsupported audio format: {suffix}. Supported: WAV, MP3, FLAC, M4A."
        )

    temp_target = None
    try:
        limit = MAX_UPLOAD_MB * 1024 * 1024
        contents = await file.read(limit + 1)

        if not contents:
            raise HTTPException(
                status_code=400,
                detail="Uploaded file is empty."
            )

        if len(contents) > limit:
            raise HTTPException(
                status_code=413,
                detail=f"File exceeds {MAX_UPLOAD_MB} MB limit."
            )

        if modality == "image":
            try:
                image = Image.open(BytesIO(contents))
                image.load()
            except (UnidentifiedImageError, OSError):
                raise HTTPException(
                    status_code=400,
                    detail="Uploaded file is not a valid image."
                )
            result = await run_in_threadpool(_predict_image_lazy, image)

        elif modality == "video":
            result = await run_in_threadpool(
                _predict_video_lazy,
                contents,
                Path(file.filename or "upload.mp4").name,
                8,
            )

        elif modality == "audio":
            result = await run_in_threadpool(
                _predict_audio_lazy,
                contents,
                Path(file.filename or "upload.wav").name,
            )

        else:  # fusion
            temp_target = UPLOAD_DIR / f"{uuid4().hex}{suffix}"
            temp_target.write_bytes(contents)
            result = await run_in_threadpool(_predict_fusion_lazy, temp_target)

        if isinstance(result, dict):
            result.setdefault("sha256", hashlib.sha256(contents).hexdigest())

        return {
            "status": "success",
            "filename": Path(file.filename or "upload").name,
            "modality": modality,
            "result": result
        }

    except HTTPException:
        raise
    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )
    except Exception as error:
        _log_and_raise_prediction_error(modality, error)
    finally:
        if temp_target is not None:
            temp_target.unlink(missing_ok=True)
        await file.close()


@app.post("/api/v1/predict/video/temporal")
async def predict_temporal(file: UploadFile = File(...)):
    suffix = Path(file.filename or "").suffix.lower()
    video_extensions = {".mp4", ".mov", ".avi"}

    if suffix not in video_extensions:
        raise HTTPException(
            status_code=415,
            detail=f"Unsupported video format: {suffix}. Use MP4, MOV or AVI."
        )

    target = UPLOAD_DIR / f"{uuid4().hex}{suffix}"

    try:
        limit = MAX_UPLOAD_MB * 1024 * 1024
        contents = await file.read(limit + 1)

        if not contents:
            raise HTTPException(
                status_code=400,
                detail="Uploaded video is empty."
            )

        if len(contents) > limit:
            raise HTTPException(
                status_code=413,
                detail=f"File exceeds {MAX_UPLOAD_MB} MB limit."
            )

        target.write_bytes(contents)
        result = await run_in_threadpool(_predict_temporal_video_lazy, target)
        if isinstance(result, dict):
            result.setdefault("sha256", hashlib.sha256(contents).hexdigest())

        return {
            "status": "success",
            "filename": Path(file.filename or "upload").name,
            "modality": "video",
            "model_type": "temporal",
            "result": result
        }

    except HTTPException:
        raise
    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )
    except Exception as error:
        _log_and_raise_prediction_error("video/temporal", error)
    finally:
        target.unlink(missing_ok=True)
        await file.close()


@app.get("/api/v1/samples")
async def list_demo_samples():
    """Returns list of curated test media for examiners and demonstration."""
    samples_dir = PROJECT_ROOT / "demo_samples"
    if not samples_dir.exists():
        samples_dir = Path(r"C:\Users\DELL\Desktop\VeriSight_Demo_Samples")

    samples = []
    if samples_dir.exists():
        for f in sorted(samples_dir.glob("*")):
            if f.is_file() and not f.name.startswith("."):
                ext = f.suffix.lower()
                modality = "audio" if ext in {".wav", ".flac", ".mp3", ".m4a"} else ("video" if ext in {".mp4", ".mov", ".avi"} else "image")
                samples.append({
                    "filename": f.name,
                    "modality": modality,
                    "size_bytes": f.stat().st_size
                })
    return {"samples": samples}


@app.get("/api/v1/samples/{filename}")
async def get_demo_sample(filename: str):
    """Serves a curated test media sample file."""
    safe_name = Path(filename).name
    samples_dir = PROJECT_ROOT / "demo_samples"
    target = samples_dir / safe_name
    if not target.is_file():
        target = Path(r"C:\Users\DELL\Desktop\VeriSight_Demo_Samples") / safe_name
    if not target.is_file():
        raise HTTPException(status_code=404, detail=f"Sample file {safe_name} not found.")
    return FileResponse(target, filename=safe_name)


@app.get("/api/v1/system/overview")
async def system_overview():
    """Returns backend-authored plain-language & technical workflow and benchmark status."""
    return get_system_overview_payload()


@app.get("/api/v1/eval/bank")
async def get_eval_bank():
    """Lists all 10-Real / 10-Fake held-out evaluation media items and verified batch metrics."""
    bank = {}
    if MANIFEST_PATH.is_file():
        bank = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    results = {}
    if OUT_RESULTS.is_file():
        results = json.loads(OUT_RESULTS.read_text(encoding="utf-8"))
    return {"bank": bank, "results": results}


@app.get("/api/v1/eval/sample/{modality}/{filename}")
async def get_eval_sample_file(modality: str, filename: str):
    """Serves a curated held-out evaluation sample safely."""
    if modality not in {"image", "audio", "video", "fusion"}:
        raise HTTPException(status_code=404, detail="Unknown evaluation modality.")
    safe_name = Path(filename).name
    target = EVAL_DIR / modality / safe_name
    if not target.is_file():
        raise HTTPException(status_code=404, detail=f"Evaluation file {safe_name} not found.")
    return FileResponse(target, filename=safe_name)


@app.post("/api/v1/eval/run-batch")
async def run_eval_batch(modality: str = "image"):
    """Executes live 10-Real / 10-Fake batch evaluation for a single modality in worker pool."""
    if modality not in {"image", "audio", "video", "fusion"}:
        raise HTTPException(status_code=400, detail="Modality must be image, audio, video, or fusion.")
    _tune_low_mem_threads()
    from .forensics.run_eval_bank import evaluate_single_modality
    try:
        return await run_in_threadpool(evaluate_single_modality, modality)
    except HTTPException:
        raise
    except Exception as error:
        _log_and_raise_prediction_error(f"eval/{modality}", error)


# =========================================================================
# STATIC FRONTEND SERVING (Vite production build on port 8000)
# =========================================================================
frontend_dist = PROJECT_ROOT / "frontend" / "dist"
if frontend_dist.is_dir():
    from fastapi.staticfiles import StaticFiles

    assets_dir = frontend_dist / "assets"
    if assets_dir.is_dir():
        app.mount("/assets", StaticFiles(directory=str(assets_dir)), name="assets")

    @app.get("/")
    async def serve_index():
        return FileResponse(frontend_dist / "index.html")

    @app.get("/{full_path:path}")
    async def serve_spa_fallback(full_path: str):
        target = frontend_dist / full_path
        if target.is_file():
            return FileResponse(target)
        return FileResponse(frontend_dist / "index.html")


