# Backend Dockerfile for pptxGeneration_alpha
# Build context: repository root
# Build command: docker build -f backend/Dockerfile -t pptx-backend .

FROM python:3.11-slim

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    git \
    && rm -rf /var/lib/apt/lists/*

# Copy and install tools package first
# This leverages Docker layer caching since tools changes less frequently
COPY tools/requirements.txt /tmp/tools-requirements.txt
RUN grep -v "git+https://github.com/NitidoTech" /tmp/tools-requirements.txt > /tmp/tools-requirements-filtered.txt || cat /tmp/tools-requirements.txt > /tmp/tools-requirements-filtered.txt && \
    pip install --no-cache-dir -r /tmp/tools-requirements-filtered.txt

COPY tools/setup.py /tmp/tools/setup.py
COPY tools/src /tmp/tools/src
RUN cd /tmp/tools && pip install -e .

# Set up application directory structure
WORKDIR /app

# Copy tools to application
COPY tools /app/tools

# Copy backend requirements and install
COPY backend/requirements.txt /app/backend/requirements.txt
RUN pip install --no-cache-dir -r /app/backend/requirements.txt

# Copy backend application code
COPY backend/app /app/backend/app

# Create storage directories
RUN mkdir -p /app/backend/storage/templates \
    /app/backend/storage/analyses \
    /app/backend/storage/outputs \
    /app/backend/storage/uploaded_files

# Set permissions
RUN chmod -R 755 /app/backend/storage

# Set working directory
WORKDIR /app/backend

# Expose port (Render will assign via $PORT env var)
EXPOSE 8000
ENV PORT=8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import requests; requests.get('http://localhost:8000/health')" || exit 1

# Run the application
# Use shell form to support environment variable substitution
CMD uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}
