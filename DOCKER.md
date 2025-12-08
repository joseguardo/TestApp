# Docker Deployment Guide

This guide explains how to build and run the pptxGeneration_alpha application using Docker.

## Prerequisites

- Docker Engine 20.10 or higher
- Docker Compose 2.0 or higher
- At least 2GB of free disk space for images

## Quick Start

### 1. Set Up Environment Variables

Copy the environment template and configure your API key:

```bash
cd /Users/joseguardo/Desktop/NITIDO/testapps/pptxGeneration_alpha
cp .env.docker .env
```

Edit `.env` and add your OpenAI API key:

```bash
OPENAI_API_KEY=sk-your-actual-api-key-here
```

### 2. Build and Start the Application

From the project directory:

```bash
docker-compose up --build
```

Or run in detached mode:

```bash
docker-compose up -d --build
```

### 3. Access the Application

- **Frontend**: http://localhost:80 (or http://localhost)
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs

### 4. Stop the Application

```bash
docker-compose down
```

To remove volumes (deletes uploaded files and templates):

```bash
docker-compose down -v
```

## Architecture

The Docker setup uses a multi-container architecture:

### Backend Container (`pptx_backend`)
- **Base Image**: Python 3.11 Slim
- **Port**: 8000
- **Framework**: FastAPI with Uvicorn
- **Dependencies**:
  - Tools package from `/NITIDO/tools`
  - Python libraries (FastAPI, python-pptx, OpenAI, etc.)
- **Storage**: Docker volume mounted at `/NITIDO/testapps/pptxGeneration_alpha/backend/storage`

### Frontend Container (`pptx_frontend`)
- **Build Stage**: Node.js 18 Alpine
- **Runtime Stage**: Nginx 1.25 Alpine
- **Port**: 80
- **Framework**: React + Vite (production build)
- **Size**: ~50MB (optimized)

### Network
- Bridge network (`pptx_network`) for inter-container communication
- Frontend can reach backend via `http://backend:8000`

### Volumes
- `pptx_storage`: Persists templates, analyses, and generated presentations

## Build Context

**IMPORTANT**: The build context is set to `/Users/joseguardo/Desktop/NITIDO/` (not the project directory) because the backend requires access to the `tools/` package.

This means:
- Dockerfile paths are relative to `/NITIDO/`
- The `.dockerignore` file is at `/NITIDO/.dockerignore`

## Environment Variables

### Required
- `OPENAI_API_KEY`: Your OpenAI API key

### Optional
- `ENVIRONMENT`: Application environment (default: `production`)
- `ALLOWED_ORIGINS`: CORS allowed origins (default: `http://localhost:80,http://localhost:5173`)
- `DEBUG`: Debug mode (default: `False`)

## Storage and Data Persistence

All uploaded templates, analyses, and generated presentations are stored in a Docker volume:

```bash
# Inspect the volume
docker volume inspect pptx_storage

# Backup the volume
docker run --rm -v pptx_storage:/data -v $(pwd):/backup alpine tar czf /backup/pptx_backup.tar.gz /data

# Restore the volume
docker run --rm -v pptx_storage:/data -v $(pwd):/backup alpine sh -c "cd /data && tar xzf /backup/pptx_backup.tar.gz --strip 1"
```

## Logs

View logs in real-time:

```bash
# All services
docker-compose logs -f

# Backend only
docker-compose logs -f backend

# Frontend only
docker-compose logs -f frontend
```

## Health Checks

Both containers have health checks configured:

```bash
# Check container health
docker ps

# Manually check backend health
curl http://localhost:8000/health

# Manually check frontend health
curl http://localhost:80/health
```

## Troubleshooting

### Build Fails with "Cannot find module 'tools'"

**Problem**: The build context is incorrect.

**Solution**: Ensure you're running `docker-compose up` from the `pptxGeneration_alpha` directory, not from the NITIDO root.

### Frontend Can't Connect to Backend

**Problem**: CORS or network configuration issue.

**Solution**:
1. Check that both containers are on the same network: `docker network inspect pptx_network`
2. Verify ALLOWED_ORIGINS includes the frontend origin
3. Check backend logs: `docker-compose logs backend`

### Storage Files Disappear After Restart

**Problem**: Volume not properly mounted.

**Solution**: Check that the volume exists: `docker volume ls | grep pptx_storage`

### Build is Very Slow

**Problem**: Large build context or not using cache.

**Solution**:
1. Ensure `.dockerignore` is at `/NITIDO/.dockerignore`
2. Use `docker-compose build` to rebuild specific services
3. Prune old images: `docker image prune`

### "Cannot allocate memory" During Build

**Problem**: Not enough memory for Docker.

**Solution**: Increase Docker memory limit in Docker Desktop settings (recommend 4GB minimum).

## Development vs Production

### Local Development (Without Docker)

For local development, continue using:

```bash
./start_app.sh
```

The api.js configuration will automatically use `http://localhost:8000`.

### Production Deployment

For production:

1. Set proper environment variables in `.env`
2. Consider using Docker secrets instead of `.env` file
3. Add reverse proxy (nginx/Traefik) for HTTPS
4. Set up monitoring and log aggregation
5. Use container orchestration (Docker Swarm/Kubernetes) for scaling

## Advanced Configuration

### Custom Ports

To change the exposed ports, edit `docker-compose.yml`:

```yaml
services:
  backend:
    ports:
      - "8080:8000"  # Map to port 8080 on host

  frontend:
    ports:
      - "3000:80"    # Map to port 3000 on host
```

### Build for Different API URL

To build frontend with a different API URL:

```bash
docker-compose build --build-arg VITE_API_URL=http://your-backend-url:8000 frontend
```

### Use External Database or Storage

Modify `docker-compose.yml` to add database services or mount external storage:

```yaml
services:
  backend:
    volumes:
      - /path/to/external/storage:/NITIDO/testapps/pptxGeneration_alpha/backend/storage
```

## Image Management

### List Images

```bash
docker images | grep pptx
```

### Remove Images

```bash
docker-compose down --rmi all
```

### Tag and Push to Registry

```bash
# Tag images
docker tag pptx-backend:latest your-registry/pptx-backend:v1.0
docker tag pptx-frontend:latest your-registry/pptx-frontend:v1.0

# Push to registry
docker push your-registry/pptx-backend:v1.0
docker push your-registry/pptx-frontend:v1.0
```

## Security Notes

1. **Never commit `.env` file to version control**
2. **Use Docker secrets for production**: Store API keys in Docker secrets
3. **Run containers as non-root user**: Add `USER` directive in Dockerfile for production
4. **Scan images for vulnerabilities**: Use `docker scan pptx-backend`
5. **Keep base images updated**: Regularly rebuild with latest base images

## Performance Optimization

### Image Sizes
- Backend: ~800MB (includes Python and all tools)
- Frontend: ~50MB (multi-stage build, nginx only)

### Build Cache
- Dependencies are cached in separate layers
- Rebuild is fast (~1-2 minutes) when only code changes

### Runtime Performance
- Frontend: Static files served by nginx (very fast)
- Backend: Uvicorn ASGI server (production-ready)

## Support

For issues or questions:
1. Check logs: `docker-compose logs`
2. Verify configuration: Review `.env` and `docker-compose.yml`
3. Test locally: Ensure the app works with `./start_app.sh`
4. Review this guide for troubleshooting steps
