# Backend API

FastAPI backend for PowerPoint generation service.

## Installation

```bash
pip install -r requirements.txt
```

## Running

```bash
uvicorn app.main:app --reload --port 8000
```

## API Documentation

Auto-generated Swagger UI available at: http://localhost:8000/docs

## Endpoints

### Health Check
- `GET /health` - Check API status

### Templates
- `POST /api/templates/upload` - Upload and analyze template

### Presentations
- `POST /api/presentations/generate` - Generate filled presentation
- `GET /api/presentations/download/{id}` - Download presentation

## Services

### TemplateService
Handles template upload, validation, and analysis using PowerPointAnalyzer.

### GenerationService
Handles presentation generation using PowerPointWriter.

## Storage

Files stored in `storage/`:
- `templates/` - Uploaded .pptx templates
- `analyses/` - JSON analysis results
- `outputs/` - Generated presentations

All files use UUID-based naming.
