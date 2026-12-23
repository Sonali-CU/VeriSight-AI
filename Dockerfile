# Stage 1: Build Multi-Tab React + Three.js Frontend
FROM node:20-slim AS frontend-builder
WORKDIR /build/frontend
COPY frontend/package*.json ./
RUN npm ci --no-audit --no-fund
COPY frontend/ ./
RUN npm run build

# Stage 2: Python CPU Multimodal Forensic Runtime
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    TORCH_HOME=/app/.cache/torch \
    MPLCONFIGDIR=/tmp/matplotlib \
    VERISIGHT_UPLOAD_DIR=/tmp/verisight_uploads \
    OMP_NUM_THREADS=1 \
    OPENBLAS_NUM_THREADS=1 \
    MKL_NUM_THREADS=1 \
    MALLOC_ARENA_MAX=2 \
    PORT=8080

RUN apt-get update && apt-get install -y --no-install-recommends \
    ffmpeg \
    libsndfile1 \
    libgl1 \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

# Non-root user compatible with Hugging Face Spaces & standard containers
RUN useradd -m -u 1000 verisight
WORKDIR /app

COPY requirements-docker.txt ./
RUN pip install --no-cache-dir --index-url https://download.pytorch.org/whl/cpu torch torchvision torchaudio && \
    pip install --no-cache-dir -r requirements-docker.txt

ARG PRELOAD_WAV2VEC2=0
RUN mkdir -p /app/.cache/torch /tmp/matplotlib /tmp/verisight_uploads && \
    python -c "import torchvision.models as m; m.efficientnet_b0(weights=m.EfficientNet_B0_Weights.IMAGENET1K_V1)" && \
    if [ "$PRELOAD_WAV2VEC2" = "1" ]; then python -c "import torchaudio; torchaudio.pipelines.WAV2VEC2_BASE.get_model()"; fi && \
    chown -R 1000:1000 /app /tmp/matplotlib /tmp/verisight_uploads && \
    chmod -R a+rwX /app/.cache/torch /tmp/matplotlib /tmp/verisight_uploads

COPY --chown=1000:1000 backend/ ./backend/
COPY --chown=1000:1000 configs/ ./configs/
COPY --chown=1000:1000 dataset_manager/ ./dataset_manager/
COPY --chown=1000:1000 models/ ./models/
COPY --chown=1000:1000 data/ ./data/
COPY --chown=1000:1000 demo_samples/ ./demo_samples/
COPY --chown=1000:1000 --from=frontend-builder /build/frontend/dist ./frontend/dist

USER 1000
RUN VERISIGHT_LOW_MEM=1 python -c "import cv2; assert hasattr(cv2, 'CascadeClassifier'); from PIL import Image; from pathlib import Path; from backend.app.inference.image_detector import predict_image; from backend.app.inference.audio_detector import predict_audio; ri = predict_image(Image.open('demo_samples/01_Authentic_Human_Face.jpeg')); ra = predict_audio(Path('demo_samples/02_Authentic_Human_Voice.flac').read_bytes(), '02.flac'); print('DOCKER_SMOKE:', ri['verdict'], ra['verdict'])"
EXPOSE 8080

CMD ["sh", "-c", "uvicorn backend.app.main:app --host 0.0.0.0 --port ${PORT:-8080}"]
