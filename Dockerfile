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
    MPLCONFIGDIR=/app/.cache/matplotlib \
    VERISIGHT_UPLOAD_DIR=/app/runtime/uploads \
    PORT=7860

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

# Pre-cache frozen WAV2VEC2_BASE weights inside the image for instant cold-start audio scans
RUN mkdir -p /app/.cache/torch /app/.cache/matplotlib /app/runtime/uploads && \
    python -c "import torchaudio; torchaudio.pipelines.WAV2VEC2_BASE.get_model()" && \
    chown -R 1000:1000 /app

COPY --chown=1000:1000 backend/ ./backend/
COPY --chown=1000:1000 configs/ ./configs/
COPY --chown=1000:1000 dataset_manager/ ./dataset_manager/
COPY --chown=1000:1000 models/ ./models/
COPY --chown=1000:1000 data/ ./data/
COPY --chown=1000:1000 demo_samples/ ./demo_samples/
COPY --chown=1000:1000 --from=frontend-builder /build/frontend/dist ./frontend/dist

USER 1000
EXPOSE 7860

CMD ["sh", "-c", "uvicorn backend.app.main:app --host 0.0.0.0 --port ${PORT:-7860}"]
