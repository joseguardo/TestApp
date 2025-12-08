# Dependency Map - pptxGeneration_alpha

## Visual Component Dependencies

### Backend Layer Dependencies

```
┌─────────────────────────────────────────────────────────────────┐
│                         app/main.py                              │
│                    (FastAPI Application)                         │
└────────────┬────────────────────────────────────────────────────┘
             │ includes routers
             │
             ├──────────────┬──────────────┬──────────────┬────────┐
             │              │              │              │        │
             ▼              ▼              ▼              ▼        ▼
    ┌────────────┐  ┌────────────┐  ┌──────────┐  ┌──────────┐  ┌──────┐
    │ templates  │  │ generation │  │  files   │  │presents  │  │health│
    │ router     │  │  router    │  │  router  │  │  router  │  │      │
    └─────┬──────┘  └─────┬──────┘  └────┬─────┘  └────┬─────┘  └──────┘
          │               │               │             │
          │ uses          │               │             │
          │               │               │             │
          ▼               ▼               ▼             ▼
    ┌────────────┐  ┌────────────┐  ┌──────────┐  ┌──────────┐
    │ template_  │  │ ai_gen_    │  │  file_   │  │generation│
    │ service    │  │ service    │  │  upload_ │  │ service  │
    └─────┬──────┘  └─────┬──────┘  │  service │  └────┬─────┘
          │               │          └────┬─────┘       │
          │               │               │             │
          └───────────────┴───────────────┴─────────────┘
                          │
                          │ all use
                          ▼
                   ┌─────────────┐
                   │ app/models  │
                   │  (Pydantic) │
                   └─────────────┘
```

### External Tools Integration

```
Backend Services
       │
       │ imports
       ▼
┌───────────────────────────────────────────────┐
│         tools/src/tools/                      │
│                                               │
│  ┌──────────────┐       ┌──────────────┐      │ 
│  │ powerpoint/  │       │   openai/    │      │
│  │              │       │              │      │
│  │ - analyzer   │       │ - responses/ │      │
│  │ - writer     │       │   - client   │      │
│  │ - models     │       │              │      │
│  └──────────────┘       └──────────────┘      │
│         ▲                      ▲              │
└─────────┼──────────────────────┼──────────────┘
          │                      │
          │ used by              │ used by
          │                      │
    ┌─────┴──────┐         ┌─────┴─────┐
    │ template_  │         │ ai_gen_   │
    │ service    │         │ service   │
    │ generation_│         │           │
    │ service    │         │           │
    └────────────┘         └───────────┘
```

### Storage Layer

```
Backend Services
       │
       │ reads/writes
       ▼
┌───────────────────────────────────────────────┐
│         backend/storage/                      │
│                                               │
│  ┌──────────────┐       ┌──────────────┐      │
│  │  JSON Files  │       │  PPTX Files  │      │
│  │              │       │              │      │
│  │ - templates_ │       │ - templates/ │      │
│  │   metadata   │       │ - outputs/   │      │
│  │ - files_     │       │ - analyses/  │      │
│  │   metadata   │       │              │      │
│  └──────────────┘       └──────────────┘      │
│         ▲                      ▲              │
└─────────┼──────────────────────┼──────────────┘
          │                      │
    ┌─────┴──────────────────────┴───────┐
    │     metadata_service.py            │
    │     (File operations)              │
    └────────────────────────────────────┘
```

---

## Frontend Layer Dependencies

```
┌──────────────────────────────────────────────────────────────────┐
│                      src/App.jsx                                 │
│                   (Main Application)                             │
└────────────┬─────────────────────────────────────────────────────┘
             │ imports components
             │
    ┌────────┼────────┬─────────┬─────────┬──────────┬────────┐
    │        │        │         │         │          │        │
    ▼        ▼        ▼         ▼         ▼          ▼        ▼
┌────────┐┌─────┐┌────────┐┌──────┐┌─────────┐┌──────────┐┌──────┐
│Template││Mode ││Fields  ││Prompt││AI Review││Generation││Down  │
│Upload  ││Select││Form    ││Def   ││         ││Progress  ││load │
└───┬────┘└──┬──┘└───┬────┘└───┬──┘└────┬────┘└────┬─────┘└──┬───┘
    │        │       │         │        │          │         │
    └────────┴───────┴─────────┴────────┴──────────┴─────────┘
                          │
                          │ all use
                          ▼
                 ┌─────────────────┐
                 │ src/services/   │
                 │   api.js        │
                 │ (Axios client)  │
                 └────────┬────────┘
                          │
                          │ HTTP calls
                          ▼
                    Backend API
```

---

## Data Flow Diagrams

### Template Upload Flow

```
User Action: Upload .pptx
       │
       ▼
┌────────────────┐
│ TemplateUpload │ (Frontend)
│    .jsx        │
└───────┬────────┘
        │ POST /api/templates/upload
        │ FormData: file, save_name
        ▼
┌────────────────┐
│  templates.py  │ (Router)
│  /upload       │
└───────┬────────┘
        │
        ▼
┌────────────────┐
│ template_      │ (Service)
│ service.py     │
└───────┬────────┘
        │
        ├─────────────────┬─────────────────┐
        ▼                 ▼                 ▼
   ┌─────────┐      ┌──────────┐     ┌──────────┐
   │PowerPoint│     │  Save    │     │  Save    │
   │ Analyzer │     │  PPTX    │     │ Metadata │
   │(External)│     │  File    │     │   JSON   │
   └────┬────┘      └──────────┘     └──────────┘
        │
        ▼
   Field Analysis
        │
        ▼
   Return to Frontend
```

### AI Generation Flow

```
User Action: Generate AI Content
       │
       ▼
┌────────────────┐
│PromptDef Form │ (Frontend)
│    .jsx        │
└───────┬────────┘
        │ POST /api/generation/{id}/generate
        ▼
┌────────────────┐
│ generation.py  │ (Router)
│  /generate     │
└───────┬────────┘
        │
        ▼
┌────────────────┐
│ ai_generation_ │ (Service)
│    service.py  │
└───────┬────────┘
        │
        ├───────────────┬──────────────┐
        ▼               ▼              ▼
   ┌─────────┐    ┌──────────┐  ┌──────────┐
   │ Schema  │    │OpenAI    │  │Concurrent│
   │Generator│    │Client    │  │Control   │
   └────┬────┘    └────┬─────┘  │(Semaphore│
        │              │        └──────────┘
        │              │
        │ creates      │ calls
        │ schema       │ API
        │              │
        └──────┬───────┘
               ▼
        OpenAI Response
               │
               ▼
        Parse with Schema
               │
               ▼
        Return Results
```

### Presentation Generation Flow

```
User Action: Generate Presentation
       │
       ▼
┌────────────────┐
│ AIContentReview│ (Frontend)
│    .jsx        │
└───────┬────────┘
        │ POST /api/presentations/generate
        │ Body: {template_id, output_filename, content}
        ▼
┌────────────────┐
│presentations.py│ (Router)
│   /generate    │
└───────┬────────┘
        │
        ▼
┌────────────────┐
│  generation_   │ (Service)
│   service.py   │
└───────┬────────┘
        │
        ├─────────────────┬─────────────────┐
        ▼                 ▼                 ▼
   ┌─────────┐      ┌──────────┐     ┌──────────┐
   │  Load   │      │PowerPoint│     │  Save    │
   │Template │      │ Writer   │     │  Output  │
   │& Analysis│     │(External)│     │   PPTX   │
   └────┬────┘      └────┬─────┘     └──────────┘
        │                │
        │                │
        └────────┬───────┘
                 ▼
          Generated PPTX
                 │
                 ▼
          Return download URL
```

---

## Critical Dependency Chains

### Chain 1: Field Definition Changes

```
Modify FieldDefinition
       │
       ├──> Affects ALL routers (validation)
       ├──> Affects ALL services (serialization)
       ├──> Affects Frontend (display)
       └──> Affects Storage (persistence)

Impact Level: 🔴 CRITICAL
Test Required: Full integration test
```

### Chain 2: API Endpoint Changes

```
Change API endpoint URL/method
       │
       ├──> Update router
       ├──> Update frontend api.js
       └──> Update component API calls

Impact Level: 🟡 MEDIUM
Test Required: Frontend + Backend integration
```

### Chain 3: Service Logic Changes

```
Modify service method
       │
       ├──> May affect router (if signature changes)
       └──> Test endpoint behavior

Impact Level: 🟢 LOW (if signature unchanged)
Test Required: Unit test service, integration test endpoint
```

---

## Import Dependency Tree

### Backend Imports

```
app/main.py
├── from fastapi import FastAPI
├── from fastapi.middleware.cors import CORSMiddleware
├── from app.routers import templates, presentations, files, generation
└── import os

app/routers/templates.py
├── from fastapi import APIRouter, UploadFile, File, HTTPException, Form
├── from typing import Optional, List
├── from app.models import TemplateAnalysisResponse, TemplateSummary, ...
└── from app.services.template_service import TemplateService

app/services/template_service.py
├── from pathlib import Path
├── from typing import List
├── import sys
├── from tools.powerpoint.analyzer import PowerPointAnalyzer  # External
├── from app.models import FieldDefinition
└── from app.services.metadata_service import MetadataService

app/services/ai_generation_service.py
├── import asyncio
├── from typing import List, Dict, Optional, Type
├── from pydantic import BaseModel
├── import sys
├── from pathlib import Path
├── from tools.openai.responses.client import ResponsesClient  # External
├── from app.models import FieldDefinition
└── from app.services.schema_generator import SchemaGenerator
```

### Frontend Imports

```
src/App.jsx
├── import { useState } from 'react'
├── import TemplateUpload from './components/TemplateUpload'
├── import TemplateLibrary from './components/TemplateLibrary'
├── import ModeSelector from './components/ModeSelector'
├── import GlobalFileManager from './components/GlobalFileManager'
├── import PromptDefinitionForm from './components/PromptDefinitionForm'
├── import GenerationProgress from './components/GenerationProgress'
├── import AIContentReview from './components/AIContentReview'
├── import FieldsForm from './components/FieldsForm'
└── import DownloadSection from './components/DownloadSection'

src/components/TemplateUpload.jsx
├── import { useState } from 'react'
└── import { uploadTemplate } from '../services/api'

src/services/api.js
├── import axios from 'axios'
└── const API_BASE_URL = 'http://localhost:8000'
```

---

## Environment Variable Dependencies

```
OPENAI_API_KEY (required)
       │
       ├──> app/main.py (validation on startup)
       ├──> tools/openai/responses/client.py (API calls)
       └──> app/services/ai_generation_service.py (AI features)

Missing Impact:
├── AI generation disabled
├── File upload to OpenAI fails
└── Warning logged at startup
```

---

## File System Dependencies

```
backend/storage/
├── templates/              (PPTX template files)
│   └── {uuid}.pptx
├── analyses/               (Template analysis JSON)
│   └── {uuid}.json
├── outputs/                (Generated presentations)
│   └── {uuid}_{filename}.pptx
├── uploaded_files/         (User files for AI context)
│   └── {file_id}_{filename}
├── templates_metadata.json (Template library)
└── files_metadata.json     (Uploaded files tracking)

Accessed by:
├── metadata_service.py     (JSON files)
├── template_service.py     (templates/, analyses/)
├── generation_service.py   (outputs/)
└── file_upload_service.py  (uploaded_files/)
```

---

## Version Compatibility Matrix

| Component | Version | Required By | Notes |
|-----------|---------|-------------|-------|
| Python | 3.8+ | FastAPI, python-pptx | Type hints required |
| FastAPI | 0.115.6 | - | Supports Pydantic v1 & v2 |
| Pydantic | 2.12.3 | FastAPI, OpenAI SDK | v2 with compatibility fixes |
| OpenAI SDK | >=1.0.0 | AI features | Supports Pydantic v1 & v2 |
| python-pptx | 1.0.2 | Template processing | - |
| Node.js | 16+ | React, Vite | ES modules |
| React | 18.3.1 | Frontend | - |
| Vite | 6.0.11 | Dev server | - |
| Axios | 1.7.9 | API calls | - |

---

## Breaking Change Matrix

| Change | Breaks | Fix Required |
|--------|--------|--------------|
| Add required field to FieldDefinition | All endpoints, storage | Add default value + migration script |
| Change API endpoint URL | Frontend calls | Update api.js |
| Modify Pydantic validator logic | Data loading | Test with old & new data |
| Change storage JSON structure | Existing data | Write migration script |
| Update external tool import path | Service imports | Update sys.path setup |
| Change OpenAI method signature | AI generation | Update service calls |

---

## Quick Troubleshooting Map

```
Error: "Field required"
├── Check: Pydantic model definition
├── Check: Request body structure
└── Fix: Add missing field or make optional

Error: "Module not found"
├── Check: sys.path includes tools/src
├── Check: Import path correct
└── Fix: Update import or sys.path

Error: "Template not found"
├── Check: storage/templates_metadata.json
├── Check: UUID correct
└── Fix: Re-upload template or fix metadata

Error: "OpenAI API error"
├── Check: OPENAI_API_KEY set
├── Check: File type (.pdf only)
└── Fix: Set env var or use PDF files

Error: "CORS error"
├── Check: app/main.py CORS config
├── Check: Frontend URL
└── Fix: Add origin to allow_origins
```

---

**Related**: See [ARCHITECTURE_GUIDE.md](ARCHITECTURE_GUIDE.md) for detailed modification patterns
