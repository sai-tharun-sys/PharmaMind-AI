# syntax=docker/dockerfile:1

FROM python:3.12-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY requirements.txt .

# Install dependencies with persistent pip cache and network retries
RUN --mount=type=cache,target=/root/.cache/pip \
    pip install --upgrade pip --retries 10 --timeout 120 && \
    pip install -r requirements.txt --retries 10 --timeout 120

# Copy application
COPY app ./app

# Create data directories
RUN mkdir -p \
    /app/.data/uploads \
    /app/.data/extracted \
    /app/.data/faiss \
    /app/.data/checkpoints

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]