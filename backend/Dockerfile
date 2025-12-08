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
RUN pip install --no-cache-dir -r /tmp/tools-requirements.txt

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

# Copy startup script
COPY backend/start.sh /app/backend/start.sh
RUN chmod +x /app/backend/start.sh

# Create storage directories
RUN mkdir -p /app/backend/storage/templates \
    /app/backend/storage/analyses \
    /app/backend/storage/outputs \
    /app/backend/storage/uploaded_files

# Set permissions
RUN chmod -R 755 /app/backend/storage

# Set working directory
WORKDIR /app/backend

# Expose port (Railway/Render will assign via $PORT env var)
EXPOSE 8000
ENV PORT=8000

# Run the application using startup script
# This ensures $PORT environment variable is properly expanded
CMD ["/app/backend/start.sh"]
