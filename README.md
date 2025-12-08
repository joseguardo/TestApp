# PowerPoint Generation Alpha

A minimalistic web application for generating filled PowerPoint presentations from templates.

## Features

- Upload PowerPoint templates (.pptx)
- Automatically detect fillable fields tagged with `<template:...>`
- Dynamic form generation based on template fields
- Fill templates while preserving all original formatting
- Download customized presentations

## Architecture

- **Backend**: FastAPI (Python)
- **Frontend**: React + Vite
- **PowerPoint Tools**: Custom analyzer and writer from `/tools/powerpoint`

## Project Structure

```
pptxGeneration_alpha/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI application
│   │   ├── models.py            # Pydantic models
│   │   ├── routers/             # API endpoints
│   │   └── services/            # Business logic
│   ├── storage/                 # File storage
│   └── requirements.txt
└── frontend/
    ├── src/
    │   ├── components/          # React components
    │   ├── services/            # API client
    │   └── App.jsx              # Main application
    └── package.json
```

## Setup & Installation

### Backend

```bash
cd backend
pip install -r requirements.txt
```

### Frontend

```bash
cd frontend
npm install
```

## Running the Application

### Quick Start (One Command)

Launch both backend and frontend simultaneously:

```bash
cd testapps/pptxGeneration_alpha
./start_app.sh
```

This will start:
- **Backend**: http://localhost:8000 (API docs at `/docs`)
- **Frontend**: http://localhost:5173

Press `Ctrl+C` to stop both services.

Logs are saved to `backend.log` and `frontend.log`.

### Manual Start (Two Terminals)

**Terminal 1 - Backend:**
```bash
cd testapps/pptxGeneration_alpha/backend
uvicorn app.main:app --reload --port 8000
```

**Terminal 2 - Frontend:**
```bash
cd testapps/pptxGeneration_alpha/frontend
npm run dev
```

## Usage

1. **Upload Template**: Upload a .pptx file with template tags
2. **Fill Fields**: Enter content for each detected field
3. **Download**: Download your customized presentation

### Template Tag Format

Templates must contain fields marked with special tags:

```
<template: field_name>
<template: field_name, description: Field description>
<template: field_name, description: Field description, example: Example content>
```

**Example:**
```
<template: title, description: Main slide title, example: Annual Report 2024>
```

## API Endpoints

### POST `/api/templates/upload`
Upload and analyze a template
- **Input**: .pptx file
- **Output**: Template ID and field definitions

### POST `/api/presentations/generate`
Generate filled presentation
- **Input**: Template ID, filename, field content
- **Output**: Presentation ID and download URL

### GET `/api/presentations/download/{presentation_id}`
Download generated presentation
- **Output**: .pptx file

## Development

### Backend Development

The backend uses:
- FastAPI for REST API
- PowerPointAnalyzer to scan templates
- PowerPointWriter to fill templates
- Pydantic for data validation

### Frontend Development

The frontend uses:
- React for UI components
- Axios for API communication
- Minimal CSS for styling

## File Storage

Files are stored locally in:
- `storage/templates/` - Uploaded templates
- `storage/analyses/` - Template analyses (JSON)
- `storage/outputs/` - Generated presentations

Files are named with UUIDs to prevent collisions.

## Error Handling

- Invalid file types are rejected
- Missing templates return 404
- Generation errors return 500 with details
- Frontend shows user-friendly error messages

## Future Enhancements

- Template library
- User authentication
- Batch generation
- Cloud storage integration
- Preview functionality
- Generation history
