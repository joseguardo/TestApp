# Change Implementation Checklist

Quick reference for making changes to pptxGeneration_alpha.

---

## 🎯 Common Changes

### ✅ Add New Field to Templates

- [ ] **Backend: Models**
  - [ ] Add field to `FieldDefinition` in `app/models.py`
  - [ ] Update `@model_validator` if field needs default value
  - [ ] Make field `Optional[T]` if not always present

- [ ] **Backend: Storage** (if needed)
  - [ ] Write migration script for existing `templates_metadata.json`
  - [ ] Test loading old templates with new field

- [ ] **Frontend: Display**
  - [ ] Update `FieldsForm.jsx` to show new field
  - [ ] Update `PromptDefinitionForm.jsx` if AI-related
  - [ ] Update `AIContentReview.jsx` if displayed in review

- [ ] **Testing**
  - [ ] Upload new template → verify field appears
  - [ ] Load old template → verify default value works
  - [ ] Generate presentation → verify field is used

---

### ✅ Add New API Endpoint

- [ ] **Backend: Router**
  - [ ] Add endpoint to `app/routers/{domain}.py`
  - [ ] Add `@router.{method}("/path")` decorator
  - [ ] Define function with proper type hints

- [ ] **Backend: Models**
  - [ ] Create request model (if POST/PUT) in `app/models.py`
  - [ ] Create response model in `app/models.py`
  - [ ] Set `response_model=ResponseModel` on endpoint

- [ ] **Backend: Service**
  - [ ] Add method to `app/services/{domain}_service.py`
  - [ ] Implement business logic
  - [ ] Return data matching response model

- [ ] **Frontend: API Client**
  - [ ] Add function to `src/services/api.js`
  - [ ] Use axios with correct method/URL
  - [ ] Handle response and errors

- [ ] **Frontend: Component**
  - [ ] Import API function
  - [ ] Call function with proper state management
  - [ ] Handle loading and error states

- [ ] **Testing**
  - [ ] Test via FastAPI `/docs` interface
  - [ ] Test from frontend component
  - [ ] Test error cases (404, 422, 500)

---

### ✅ Modify Template Analysis

- [ ] **External Tool**
  - [ ] Update `tools/src/tools/powerpoint/analyzer.py`
  - [ ] Change field detection logic
  - [ ] Update return structure if needed

- [ ] **Backend: Models** (if structure changes)
  - [ ] Update `FieldDefinition` in `app/models.py`
  - [ ] Add new attributes for captured data

- [ ] **Backend: Service**
  - [ ] Verify `template_service.py` handles new structure
  - [ ] Update serialization if needed

- [ ] **Storage**
  - [ ] Check `storage/analyses/{uuid}.json` format
  - [ ] Write migration if format changes

- [ ] **Testing**
  - [ ] Upload test template
  - [ ] Verify new fields detected
  - [ ] Check analysis JSON file

---

### ✅ Add AI Generation Feature

- [ ] **Backend: Service**
  - [ ] Add method to `ai_generation_service.py`
  - [ ] Use `ResponsesClient.generate()`
  - [ ] Handle concurrency with semaphore
  - [ ] Return `AIGenerationResult`

- [ ] **Backend: Schema** (if structured output)
  - [ ] Update `schema_generator.py`
  - [ ] Create Pydantic schema for AI response

- [ ] **Backend: Router**
  - [ ] Add endpoint to `app/routers/generation.py`
  - [ ] Call service method
  - [ ] Return proper response model

- [ ] **Backend: Models**
  - [ ] Add request model
  - [ ] Add response model

- [ ] **Frontend: Component**
  - [ ] Create or update component
  - [ ] Add UI for new feature
  - [ ] Call API endpoint

- [ ] **Testing**
  - [ ] Test with real OpenAI API
  - [ ] Test error handling (API errors, rate limits)
  - [ ] Test concurrent requests

---

### ✅ Add New File Type Support

- [ ] **Backend: Validation**
  - [ ] Update allowed types in `file_upload_service.py`
  - [ ] Add file extension check

- [ ] **Backend: OpenAI**
  - [ ] Verify OpenAI supports this file type
  - [ ] Update error handling for rejected types

- [ ] **Frontend: Upload**
  - [ ] Update `accept` attribute in file input
  - [ ] Update validation message

- [ ] **Testing**
  - [ ] Upload new file type
  - [ ] Verify OpenAI accepts it
  - [ ] Test AI generation with file

---

### ✅ Add New Workflow Step

- [ ] **Frontend: State Management**
  - [ ] Update `App.jsx` state machine
  - [ ] Add new step constant
  - [ ] Update step transitions

- [ ] **Frontend: Component**
  - [ ] Create component for new step
  - [ ] Add to `App.jsx` conditional rendering
  - [ ] Wire up navigation (Next/Back buttons)

- [ ] **Backend: Endpoint** (if needed)
  - [ ] Create endpoint for step action
  - [ ] Add service logic

- [ ] **Testing**
  - [ ] Test full workflow with new step
  - [ ] Test skipping step (if optional)
  - [ ] Test navigation forward/backward

---

## 🐛 Bug Fix Checklist

### Pydantic Validation Error (422)

- [ ] Check request body matches model exactly
- [ ] Verify all required fields present
- [ ] Check field types match (str vs int, etc.)
- [ ] Review `@model_validator` logic
- [ ] Test with `/docs` interface

### Import Error (ModuleNotFoundError)

- [ ] Verify import path correct
- [ ] Check `sys.path.insert()` in service file
- [ ] Verify external tool exists at path
- [ ] Check Python path in environment

### Template/File Not Found (404)

- [ ] Verify UUID correct
- [ ] Check file exists in storage directory
- [ ] Check metadata JSON has entry
- [ ] Verify file permissions

### OpenAI API Error

- [ ] Check `OPENAI_API_KEY` environment variable
- [ ] Verify file type is .pdf
- [ ] Check API quota/rate limits
- [ ] Review OpenAI error message

### CORS Error

- [ ] Check `app/main.py` CORS configuration
- [ ] Verify frontend URL in `allow_origins`
- [ ] Check browser console for details
- [ ] Test with CORS disabled temporarily

---

## 🧪 Testing Checklist

### Before Committing

- [ ] **Backend**
  - [ ] All Pydantic models validate correctly
  - [ ] All endpoints return expected status codes
  - [ ] Error handling works (400, 404, 500)
  - [ ] Storage files update correctly

- [ ] **Frontend**
  - [ ] No console errors
  - [ ] All API calls complete successfully
  - [ ] Loading states show properly
  - [ ] Error messages display to user

- [ ] **Integration**
  - [ ] Full manual workflow test
  - [ ] Full AI workflow test
  - [ ] Test with old metadata (backward compatibility)
  - [ ] Test with new data

- [ ] **Edge Cases**
  - [ ] Missing/invalid files
  - [ ] Empty responses
  - [ ] Network errors
  - [ ] Concurrent requests

---

## 📦 Deployment Checklist

### Before Deploying

- [ ] **Environment**
  - [ ] `.env` file configured
  - [ ] `OPENAI_API_KEY` set
  - [ ] Storage directories exist

- [ ] **Dependencies**
  - [ ] `pip install -r requirements.txt` successful
  - [ ] `npm install` successful
  - [ ] Python 3.8+ installed
  - [ ] Node.js 16+ installed

- [ ] **Migration** (if needed)
  - [ ] Backup `storage/` directory
  - [ ] Run migration script
  - [ ] Verify old data loads

- [ ] **Testing**
  - [ ] Run backend: `uvicorn app.main:app --reload`
  - [ ] Run frontend: `npm run dev`
  - [ ] Test full workflow
  - [ ] Check logs for errors

---

## 🔄 Migration Script Template

Use this when changing storage structure:

```python
#!/usr/bin/env python3
"""
Migration: Add 'new_field' to FieldDefinition
Date: YYYY-MM-DD
"""

import json
from pathlib import Path

STORAGE_DIR = Path(__file__).parent / "storage"
METADATA_FILE = STORAGE_DIR / "templates_metadata.json"

def migrate():
    # Backup
    backup_file = METADATA_FILE.with_suffix('.json.backup')
    print(f"Creating backup: {backup_file}")
    with open(METADATA_FILE) as f:
        data = json.load(f)
    with open(backup_file, 'w') as f:
        json.dump(data, f, indent=2)

    # Migrate
    print("Migrating...")
    for template_id, template_data in data.items():
        for field in template_data.get('fields', []):
            if 'new_field' not in field:
                field['new_field'] = 'default_value'
                print(f"  Updated field in template {template_id}")

    # Save
    print("Saving...")
    with open(METADATA_FILE, 'w') as f:
        json.dump(data, f, indent=2)

    print("✓ Migration complete")

if __name__ == '__main__':
    migrate()
```

---

## 📝 Code Review Checklist

### Reviewing Changes

- [ ] **Code Quality**
  - [ ] Type hints used consistently
  - [ ] Error handling present
  - [ ] No hardcoded values (use constants/config)
  - [ ] Docstrings for new functions

- [ ] **Pydantic Models**
  - [ ] All fields have type annotations
  - [ ] Optional fields have defaults
  - [ ] Validators handle edge cases
  - [ ] Model names are descriptive

- [ ] **API Design**
  - [ ] Endpoints follow REST conventions
  - [ ] Response models specified
  - [ ] Status codes appropriate
  - [ ] Error messages helpful

- [ ] **Frontend**
  - [ ] PropTypes defined (if using)
  - [ ] State management clean
  - [ ] No API calls in render
  - [ ] Loading/error states handled

- [ ] **Security**
  - [ ] No secrets in code
  - [ ] File uploads validated
  - [ ] User input sanitized
  - [ ] CORS configured properly

---

## 🚀 Quick Commands

```bash
# Start backend
cd backend
uvicorn app.main:app --reload --port 8000

# Start frontend
cd frontend
npm run dev

# Start both (Linux/Mac)
./start_app.sh

# Install backend dependencies
cd backend
pip install -r requirements.txt

# Install frontend dependencies
cd frontend
npm install

# Run migration script
cd backend
python migrations/YYYY_MM_DD_description.py

# Check Python imports
cd backend
python -c "from app.models import FieldDefinition; print('OK')"

# Test OpenAI connection
cd backend
python -c "from tools.openai.responses.client import ResponsesClient; client = ResponsesClient(); print('OK')"
```

---

## 📚 File Quick Reference

```
Key Files by Task:

Add field to templates:
  → app/models.py (FieldDefinition)
  → frontend/src/components/FieldsForm.jsx

Add API endpoint:
  → app/routers/{domain}.py
  → app/services/{domain}_service.py
  → frontend/src/services/api.js

Change AI logic:
  → app/services/ai_generation_service.py
  → app/services/schema_generator.py

Change template analysis:
  → tools/src/tools/powerpoint/analyzer.py
  → app/services/template_service.py

Change storage format:
  → app/services/metadata_service.py
  → migrations/ (create new script)

Update UI:
  → frontend/src/components/{Component}.jsx
  → frontend/src/App.jsx (if workflow changes)
```

---

**Related Documentation:**
- [ARCHITECTURE_GUIDE.md](ARCHITECTURE_GUIDE.md) - Detailed patterns
- [DEPENDENCY_MAP.md](DEPENDENCY_MAP.md) - Visual dependencies
- [README.md](README.md) - Setup and usage (if exists)
