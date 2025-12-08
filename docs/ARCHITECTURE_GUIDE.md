# pptxGeneration_alpha - Architecture & Interconnection Guide

## 🎯 Purpose
This guide maps how different parts of the application interconnect. Use this when adding new features to understand what else needs to be updated.

---

## 📊 Data Flow Architecture

```
User Request → FastAPI Router → Service Layer → External Tools → Storage
     ↓              ↓                ↓              ↓            ↓
  Frontend      Validation       Business        PowerPoint    Files
   (React)      (Pydantic)       Logic          /OpenAI      (JSON/PPTX)
```

---

## 🔗 Core Interconnections

### 1. **Adding a New Field to Templates**

When you add a new field attribute to templates, update these files:

```
1. app/models.py
   └─> FieldDefinition class
       ├─> Add new attribute
       └─> Update model_validator if needed

2. Backend propagation (automatic via Pydantic):
   ├─> app/routers/templates.py (uses FieldDefinition)
   ├─> app/routers/generation.py (uses FieldDefinition)
   ├─> app/services/template_service.py (serializes FieldDefinition)
   └─> app/services/schema_generator.py (reads FieldDefinition)

3. Frontend files:
   ├─> src/components/FieldsForm.jsx (manual entry)
   ├─> src/components/PromptDefinitionForm.jsx (AI prompts)
   └─> src/components/AIContentReview.jsx (review UI)

4. Storage (may need migration):
   └─> storage/templates_metadata.json (existing data)
```

**Migration checklist:**
- [ ] Add field to `FieldDefinition` model
- [ ] Update `model_validator` to handle old data without this field
- [ ] Add UI components to display/edit new field
- [ ] Consider migration script for existing metadata

---

### 2. **Adding a New API Endpoint**

Follow this chain:

```
1. app/routers/{domain}.py
   └─> Create new @router endpoint
       ├─> Define request/response models in app/models.py
       └─> Call service layer method

2. app/services/{domain}_service.py
   └─> Implement business logic
       ├─> Use external tools if needed
       └─> Handle storage operations

3. app/models.py
   └─> Add Pydantic models for:
       ├─> Request body (if POST/PUT)
       └─> Response schema

4. app/main.py
   └─> Include router (if new domain)
       app.include_router(new_router)

5. Frontend: src/services/api.js
   └─> Add API client function
       export const newEndpoint = async (data) => {...}

6. Frontend: Component
   └─> Import and use API function
```

---

### 3. **Modifying Template Analysis Logic**

Changes ripple through:

```
tools/src/tools/powerpoint/analyzer.py
   └─> Update field detection logic
       ↓
backend/app/services/template_service.py
   └─> process_template() receives new analysis
       ↓
backend/app/models.py
   └─> FieldDefinition may need new attributes
       ↓
storage/analyses/{template_id}.json
   └─> New analysis structure saved
       ↓
backend/app/routers/templates.py
   └─> Returns updated field data
       ↓
frontend/src/components/TemplateUpload.jsx
   └─> Displays new field information
```

**Example**: Adding field position tracking
1. Modify `PowerPointAnalyzer` to capture position
2. Add `position` to `FieldDefinition`
3. Update frontend to show position visually

---

### 4. **Adding AI Generation Features**

New AI capabilities require updates to:

```
1. AI Service Layer:
   app/services/ai_generation_service.py
   └─> Add new generation method
       ├─> Use tools.openai.responses.client.ResponsesClient
       └─> Return AIGenerationResult

2. Models:
   app/models.py
   └─> Add request/response models
       (e.g., NewGenerationRequest, NewGenerationResponse)

3. Router:
   app/routers/generation.py
   └─> Add endpoint that calls AI service

4. Schema Generator (if using structured output):
   app/services/schema_generator.py
   └─> Create Pydantic schema for AI response

5. Frontend Components:
   ├─> src/components/PromptDefinitionForm.jsx (configure prompts)
   ├─> src/components/GenerationProgress.jsx (show progress)
   └─> src/components/AIContentReview.jsx (review results)

6. API Client:
   src/services/api.js
   └─> Add function to call new endpoint
```

---

## 🔄 Critical Update Chains

### Chain 1: Storage Schema Changes

```
Modify: storage/{type}_metadata.json structure
   ↓
Update: app/services/metadata_service.py
   └─> save_*() and get_*() methods
   ↓
Update: app/models.py
   └─> Pydantic models
   ↓
Consider: Migration script
   └─> Update existing JSON files
```

### Chain 2: Pydantic Model Changes

```
Modify: app/models.py (BaseModel)
   ↓
Automatic: FastAPI validation updates
   ↓
Update: Frontend TypeScript/PropTypes (if typed)
   ↓
Test: API endpoints still work
```

### Chain 3: External Tool Integration

```
Add: New tool in tools/src/tools/{category}/
   ↓
Import: In app/services/{domain}_service.py
   ↓
Path: Update sys.path if needed (see ai_generation_service.py:8)
   ↓
Call: Use tool in service method
   ↓
Test: Integration with FastAPI
```

---

## 📁 File Responsibility Matrix

| Component | Responsibility | Depends On | Depended By |
|-----------|---------------|------------|-------------|
| **app/models.py** | Data validation & serialization | Pydantic | All routers, all services |
| **app/routers/*.py** | HTTP endpoints & routing | FastAPI, models, services | Frontend API calls |
| **app/services/*.py** | Business logic | External tools, storage | Routers |
| **app/main.py** | App initialization & CORS | All routers | - |
| **tools/** | External integrations | OpenAI, python-pptx | Services |
| **storage/** | Persistence layer | - | Metadata services |
| **frontend/src/services/api.js** | Backend communication | Axios | All components |
| **frontend/src/components/*.jsx** | UI components | API service | App.jsx |

---

## 🛠️ Common Modification Patterns

### Pattern 1: Add New Template Property

**Example**: Add a "category" field to templates

```python
# 1. Update model
class FieldDefinition(BaseModel):
    name: str
    template: str
    description: Optional[str] = None
    example: Optional[str] = None
    category: Optional[str] = None  # ← NEW

# 2. Template service already handles this (uses model_dump())
# No changes needed!

# 3. Update frontend form
// src/components/TemplateUpload.jsx
const [category, setCategory] = useState('');
// Add input field for category
```

### Pattern 2: Add New Generation Mode

**Example**: Add "Hybrid" mode (Manual + AI)

```javascript
// 1. Frontend: Update mode selector
// src/components/ModeSelector.jsx
const modes = ['manual', 'ai', 'hybrid'];  // ← Add hybrid

// 2. Frontend: Add hybrid workflow component
// src/components/HybridMode.jsx
export default function HybridMode({ ... }) { ... }

// 3. Backend: Add generation endpoint (if needed)
// app/routers/generation.py
@router.post("/hybrid-generate")
async def hybrid_generate(...) { ... }
```

### Pattern 3: Add File Type Support

**Example**: Support .docx files for AI context

```python
# 1. Update file upload service
# app/services/file_upload_service.py
ALLOWED_TYPES = ['.pdf', '.docx']  # ← Add .docx

# 2. Update validation
def validate_file_type(filename: str):
    # Check extension

# 3. Test with OpenAI API
# OpenAI may reject certain types - handle gracefully

# 4. Update frontend
// src/components/GlobalFileManager.jsx
accept=".pdf,.docx"  // ← Update accept attribute
```

---

## 🧩 Integration Points

### PowerPoint Tools Integration

```
Location: tools/src/tools/powerpoint/
Files used:
  - analyzer.py → Template field detection
  - writer.py → Presentation generation
  - models.py → Shared data structures

Backend usage:
  - app/services/template_service.py:40
      from tools.powerpoint.analyzer import PowerPointAnalyzer

  - app/services/generation_service.py:15
      from tools.powerpoint.writer import PowerPointWriter

Path setup:
  - Add tools to sys.path in services that use it
    tools_path = Path(__file__).parent.parent.parent.parent.parent.parent / "tools" / "src"
    sys.path.insert(0, str(tools_path))
```

### OpenAI Integration

```
Location: tools/src/tools/openai/
Files used:
  - responses/client.py → AI content generation

Backend usage:
  - app/services/ai_generation_service.py:11
      from tools.openai.responses.client import ResponsesClient

Methods:
  - .generate() → Generate with optional files
  - .upload_file() → Upload file to OpenAI
  - .agenerate() → Async version

Response handling:
  - Returns parsed Pydantic object when schema provided
  - Returns string for plain text
```

---

## 🔐 Environment & Configuration

### Required Environment Variables

```bash
# backend/.env
OPENAI_API_KEY=sk-...  # Required for AI features
```

### Configuration Points

```
1. Backend:
   - app/main.py:12 → CORS origins
   - app/services/ai_generation_service.py:45 → max_concurrent
   - app/routers/*.py → API route prefixes

2. Frontend:
   - vite.config.js → Dev server port
   - src/services/api.js → Backend URL

3. Storage:
   - backend/storage/ → File storage location
   - Metadata files → JSON persistence
```

---

## 🧪 Testing New Features

### Testing Checklist

When adding new features, test these integration points:

```
□ Pydantic validation
  └─> Send invalid data to endpoint
  └─> Verify 422 response with clear error

□ Storage persistence
  └─> Create data → Restart server → Verify data exists

□ Frontend ↔ Backend
  └─> Check network tab for request/response
  └─> Verify CORS headers

□ Error handling
  └─> Test error paths (missing file, invalid ID, etc.)
  └─> Verify user-friendly error messages

□ Backward compatibility
  └─> Test with old metadata format
  └─> Verify model_validator handles missing fields
```

---

## 📝 Adding New Workflow Steps

### Current Workflow: Manual Mode

```
1. Upload template → TemplateUpload.jsx → POST /api/templates/upload
2. View fields → FieldsForm.jsx → Display analysis result
3. Fill fields → User input → State management
4. Generate → api.generatePresentation() → POST /api/presentations/generate
5. Download → DownloadSection.jsx → GET /api/presentations/download/{id}
```

### Current Workflow: AI Mode

```
1. Upload template → TemplateUpload.jsx → POST /api/templates/upload
2. Upload files → GlobalFileManager.jsx → POST /api/files/upload
3. Define prompts → PromptDefinitionForm.jsx → POST /api/templates/{id}/prompts
4. Generate AI → api.generateAIContent() → POST /api/generation/{id}/generate
5. Review → AIContentReview.jsx → Display + edit results
6. Regenerate (optional) → POST /api/generation/{id}/regenerate/{field}
7. Generate PPTX → api.generatePresentation() → POST /api/presentations/generate
8. Download → DownloadSection.jsx → GET /api/presentations/download/{id}
```

### Adding a New Step

**Example**: Add "Preview" step before download

```
1. Backend:
   - Add preview endpoint: GET /api/presentations/preview/{id}
   - Return slide thumbnails or text content

2. Service:
   - app/services/generation_service.py
   - Add generate_preview() method using python-pptx

3. Frontend:
   - Create src/components/PresentationPreview.jsx
   - Call api.previewPresentation(id)
   - Display slides in gallery view

4. App Flow:
   - Update src/App.jsx state machine
   - Add "preview" step between generate and download
```

---

## 🚨 Breaking Change Indicators

Watch for these when making changes:

### ⚠️ High Impact Changes

```
1. Modifying FieldDefinition structure
   Impact: All services, all routers, frontend, storage
   Solution: Add model_validator for backward compatibility

2. Changing API endpoint paths
   Impact: Frontend API calls break
   Solution: Keep old endpoints or version API (/v1/, /v2/)

3. Changing storage JSON structure
   Impact: Existing data becomes unreadable
   Solution: Write migration script BEFORE deploying

4. Modifying Pydantic model validators
   Impact: Data validation behavior changes
   Solution: Extensive testing with old and new data

5. Changing OpenAI tool imports/methods
   Impact: AI generation breaks
   Solution: Test thoroughly, check OpenAI SDK version
```

### ✅ Low Impact Changes

```
1. Adding new optional fields (with defaults)
2. Adding new endpoints (doesn't affect existing)
3. Adding new frontend components
4. Updating UI styling
5. Adding new service methods (if backward compatible)
```

---

## 📖 Quick Reference: Where to Make Changes

| Want to... | Update These Files |
|------------|-------------------|
| Add template field | `models.py` → `FieldDefinition` + Frontend forms |
| Add API endpoint | `routers/{domain}.py` → `services/{domain}_service.py` → `models.py` → `frontend/api.js` |
| Change AI prompts | `components/PromptDefinitionForm.jsx` → `models.py` (if schema changes) |
| Add file type | `services/file_upload_service.py` → `components/GlobalFileManager.jsx` |
| Modify analysis | `tools/powerpoint/analyzer.py` → Test entire template flow |
| Change storage | `services/metadata_service.py` → Write migration script |
| Add workflow step | `App.jsx` (state) → New component → New API endpoint (if needed) |
| Update validation | `models.py` (validators) → Test API endpoints |

---

## 🎓 Learning Path for New Developers

1. **Start here**: Read `app/main.py` to understand app initialization
2. **Understand data**: Study `app/models.py` for all data structures
3. **Follow a request**: Trace one endpoint from frontend → router → service → storage
4. **Test locally**: Upload a template and generate a presentation
5. **Read this guide**: Come back when adding features

---

## 📚 Related Documentation

- FastAPI: https://fastapi.tiangolo.com/
- Pydantic v2: https://docs.pydantic.dev/latest/
- React: https://react.dev/
- python-pptx: https://python-pptx.readthedocs.io/
- OpenAI API: https://platform.openai.com/docs/

---

## 🐛 Debugging Checklist

When something breaks after changes:

```
1. Check Pydantic validation errors (422 responses)
   └─> Look at FastAPI /docs for schema requirements

2. Check file paths and imports
   └─> Verify sys.path includes tools directory

3. Check storage files
   └─> Inspect JSON files in backend/storage/

4. Check model_validator logic
   └─> Print debug info in validator

5. Check backend logs
   └─> Run uvicorn without --reload to see full traceback

6. Check CORS
   └─> Verify frontend origin in app/main.py CORS config

7. Check network tab
   └─> Inspect request/response in browser DevTools
```

---

**Last Updated**: November 2025
**Version**: 1.0 (Pydantic v2, FastAPI 0.115.6)
