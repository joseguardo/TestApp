from fastapi import APIRouter, UploadFile, File, HTTPException, Form
from typing import Optional, List
from app.models import (
    TemplateAnalysisResponse, TemplateSummary, TemplateDetail, FieldDefinition,
    SavePromptsRequest, FieldPromptResponse, FieldPromptData
)
from app.services.template_service import TemplateService
from app.services.docx_template_service import DocxTemplateService
from app.services.prompt_generator_service import PromptGeneratorService

router = APIRouter(prefix="/api/templates", tags=["templates"])
template_service = TemplateService()
docx_service = DocxTemplateService()
prompt_generator = PromptGeneratorService()


@router.post("/upload", response_model=TemplateAnalysisResponse)
async def upload_template(
    file: UploadFile = File(...),
    save_name: Optional[str] = Form(None)
):
    """Upload and analyze a template (PowerPoint or Word)"""
    try:
        # Read file content
        content = await file.read()

        # Detect document type from extension
        filename_lower = file.filename.lower()
        if filename_lower.endswith('.pptx'):
            service = template_service
            document_type = "pptx"
        elif filename_lower.endswith('.docx'):
            service = docx_service
            document_type = "docx"
        else:
            raise ValueError("Only .pptx and .docx files are supported")

        # Process template
        template_id, fields, slide_count = await service.process_template(
            content, file.filename
        )

        # Save to library if requested
        saved = False
        if save_name:
            await service.save_template_metadata(
                template_id=template_id,
                name=save_name,
                original_filename=file.filename,
                fields=fields,
                slide_count=slide_count
            )
            saved = True

        return TemplateAnalysisResponse(
            template_id=template_id,
            fields=fields,
            slide_count=slide_count,
            saved=saved,
            document_type=document_type
        )

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to process template: {str(e)}")


@router.get("", response_model=List[TemplateSummary])
async def list_templates():
    """List all saved templates"""
    try:
        templates = template_service.list_saved_templates()
        return [TemplateSummary(**t) for t in templates]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to list templates: {str(e)}")


@router.get("/{template_id}", response_model=TemplateDetail)
async def get_template(template_id: str):
    """Get template details"""
    try:
        template = template_service.get_saved_template(template_id)
        if not template:
            raise HTTPException(status_code=404, detail="Template not found")

        # Convert fields dict to FieldDefinition objects
        fields = [FieldDefinition(**f) for f in template["fields"]]
        template["fields"] = fields

        return TemplateDetail(**template)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get template: {str(e)}")


@router.delete("/{template_id}")
async def delete_template(template_id: str):
    """Delete a saved template"""
    try:
        # Try to get template metadata to determine type
        template = template_service.get_saved_template(template_id)
        if not template:
            raise FileNotFoundError(f"Template not found: {template_id}")

        # Use appropriate service based on document type
        doc_type = template.get('document_type', 'pptx')
        service = docx_service if doc_type == 'docx' else template_service

        await service.delete_template(template_id)
        return {"message": "Template deleted successfully"}
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to delete template: {str(e)}")


@router.post("/{template_id}/prompts")
async def save_prompts(template_id: str, request: SavePromptsRequest):
    """Save field prompts for a template"""
    try:
        print(f"[DEBUG] Saving prompts for template: {template_id}")
        print(f"[DEBUG] Number of prompts: {len(request.prompts)}")
        print(f"[DEBUG] Auto-generated: {request.auto_generated}")
        prompts_dict = {k: v.model_dump() for k, v in request.prompts.items()}
        template_service.metadata_service.save_field_prompts(
            template_id,
            prompts_dict,
            auto_generated=request.auto_generated
        )
        print(f"[DEBUG] Prompts saved successfully")
        return {"message": "Prompts saved successfully"}
    except ValueError as e:
        print(f"[DEBUG] ValueError: {e}")
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        print(f"[DEBUG] Exception: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to save prompts: {str(e)}")


@router.get("/{template_id}/prompts", response_model=FieldPromptResponse)
async def get_prompts(template_id: str):
    """Get field prompts for a template"""
    try:
        prompts = template_service.metadata_service.get_field_prompts(template_id)
        if prompts is None:
            raise HTTPException(status_code=404, detail="Template not found")

        prompts_model = {k: FieldPromptData(**v) for k, v in prompts.items()}
        return FieldPromptResponse(template_id=template_id, prompts=prompts_model)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get prompts: {str(e)}")


@router.put("/{template_id}/prompts/{field_name}")
async def update_field_prompt(template_id: str, field_name: str, prompt_data: FieldPromptData):
    """Update prompt for a single field"""
    try:
        template_service.metadata_service.update_single_field_prompt(
            template_id, field_name, prompt_data.model_dump()
        )
        return {"message": "Field prompt updated successfully"}
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to update field prompt: {str(e)}")


@router.post("/{template_id}/prompts/generate", response_model=FieldPromptResponse)
async def generate_prompts(template_id: str):
    """
    Automatically generate field prompts using AI for all fields in a template.

    This endpoint analyzes the template's fields and generates context-aware prompts
    that build upon each other sequentially. The generated prompts can be reviewed
    and edited before being saved via the POST /{template_id}/prompts endpoint.
    """
    try:
        # Get template metadata
        template = template_service.get_saved_template(template_id)
        if not template:
            raise HTTPException(status_code=404, detail="Template not found")

        # Extract fields and document type
        fields = template.get("fields", [])
        document_type = template.get("document_type", "pptx")

        if not fields:
            raise HTTPException(status_code=400, detail="Template has no fields to generate prompts for")

        # Generate prompts
        generated_prompts = await prompt_generator.generate_prompts(
            fields=fields,
            document_type=document_type
        )

        # Convert to FieldPromptData models
        prompts_model = {k: FieldPromptData(**v) for k, v in generated_prompts.items()}

        return FieldPromptResponse(template_id=template_id, prompts=prompts_model)

    except HTTPException:
        raise
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate prompts: {str(e)}")
