from fastapi import APIRouter, HTTPException
from typing import List
from app.models import (
    GenerationRequest, AIGeneratedContent, RegenerateFieldRequest, FieldDefinition,
    BatchPromptRefinementRequest, BatchRefinementResponse, RefinedPromptResult
)
from app.services.ai_generation_service import AIGenerationService
from app.services.template_service import TemplateService
from app.services.file_metadata_service import FileMetadataService
from app.services.prompt_tuning_service import PromptTuningService
from pathlib import Path

router = APIRouter(prefix="/api/generation", tags=["generation"])

# Initialize services
ai_service = AIGenerationService(max_concurrent=3)
template_service = TemplateService()
prompt_tuning_service = PromptTuningService()

STORAGE_DIR = Path(__file__).parent.parent.parent / "storage"
FILES_METADATA_FILE = STORAGE_DIR / "files_metadata.json"
file_metadata_service = FileMetadataService(FILES_METADATA_FILE)


@router.post("/{template_id}/generate", response_model=List[AIGeneratedContent])
async def generate_all_fields(template_id: str):
    """
    Generate AI content for all fields using saved prompts.

    Args:
        template_id: Template identifier

    Returns:
        List of AIGeneratedContent with results for each field
    """
    try:
        # Get template metadata
        template = template_service.get_saved_template(template_id)
        if not template:
            raise HTTPException(status_code=404, detail="Template not found")

        # Get field prompts
        prompts = template_service.metadata_service.get_field_prompts(template_id)
        if not prompts:
            raise HTTPException(
                status_code=400,
                detail="No prompts defined for this template. Define prompts first."
            )

        # Convert fields dict to FieldDefinition objects
        fields = [FieldDefinition(**f) for f in template["fields"]]

        # Get all uploaded file IDs
        all_files = file_metadata_service.list_files()
        all_file_ids = [f["file_id"] for f in all_files]

        # Check if prompts were auto-generated (smart default)
        is_auto_generated = template_service.metadata_service.is_prompts_auto_generated(template_id)

        # Generate content for all fields
        # Use sequential mode if prompts were auto-generated (they have {field_name} references)
        results = await ai_service.generate_all_fields(
            template_id=template_id,
            fields=fields,
            prompts=prompts,
            all_file_ids=all_file_ids,
            sequential=is_auto_generated  # Smart default: auto-generated → sequential
        )

        # Convert results to response model
        return [
            AIGeneratedContent(
                field_name=r.field_name,
                content=r.content,
                prompt_used=r.prompt_used,
                status=r.status,
                error_message=r.error_message
            )
            for r in results
        ]

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate content: {str(e)}"
        )


@router.post("/{template_id}/regenerate/{field_name}", response_model=AIGeneratedContent)
async def regenerate_field(
    template_id: str,
    field_name: str,
    request: RegenerateFieldRequest
):
    """
    Regenerate content for a single field.

    Args:
        template_id: Template identifier
        field_name: Name of the field to regenerate
        request: Regeneration request with prompt and file scope

    Returns:
        AIGeneratedContent with new content
    """
    try:
        # Get template metadata
        template = template_service.get_saved_template(template_id)
        if not template:
            raise HTTPException(status_code=404, detail="Template not found")

        # Find the field (check both 'name' and 'template' for backward compatibility)
        field_dict = next(
            (f for f in template["fields"] if f.get("name") == field_name or f.get("template") == field_name),
            None
        )
        if not field_dict:
            raise HTTPException(status_code=404, detail=f"Field '{field_name}' not found")

        field = FieldDefinition(**field_dict)

        # Get all uploaded file IDs
        all_files = file_metadata_service.list_files()
        all_file_ids = [f["file_id"] for f in all_files]

        # Regenerate content
        result = await ai_service.regenerate_single_field(
            field=field,
            prompt=request.prompt,
            file_scope=request.file_scope,
            selected_files=request.selected_files,
            all_file_ids=all_file_ids
        )

        return AIGeneratedContent(
            field_name=result.field_name,
            content=result.content,
            prompt_used=result.prompt_used,
            status=result.status,
            error_message=result.error_message
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to regenerate field: {str(e)}"
        )


@router.post("/{template_id}/refine-prompts", response_model=BatchRefinementResponse)
async def refine_prompts(template_id: str, request: BatchPromptRefinementRequest):
    """
    Refine multiple prompts based on user feedback (batch operation, max 5 at a time).
    Auto-saves refined prompts to template metadata.

    Args:
        template_id: Template identifier
        request: Batch refinement request with feedback for multiple fields

    Returns:
        BatchRefinementResponse with refined prompts and status for each field
    """
    try:
        # Get template metadata
        template = template_service.get_saved_template(template_id)
        if not template:
            raise HTTPException(status_code=404, detail="Template not found")

        # Prepare refinement requests with field context
        refinement_requests = []
        for ref_req in request.refinements:
            # Find field definition for context
            field_dict = next(
                (f for f in template["fields"] if f.get("name") == ref_req.field_name),
                None
            )

            refinement_requests.append({
                "field_name": ref_req.field_name,
                "original_prompt": ref_req.original_prompt,
                "generated_content": ref_req.generated_content,
                "rating": ref_req.feedback.rating,
                "feedback_text": ref_req.feedback.feedback_text,
                "field_description": field_dict.get("description") if field_dict else None,
                "field_example": field_dict.get("example") if field_dict else None
            })

        # Refine prompts (max 5 at a time)
        results = await prompt_tuning_service.refine_multiple_prompts(
            refinement_requests=refinement_requests,
            max_concurrent=5
        )

        # Auto-save successful refinements to metadata
        successful_refinements = 0
        failed_refinements = 0
        refined_results = []

        for result in results:
            if result["status"] == "success":
                # Save refined prompt to metadata
                try:
                    template_service.metadata_service.update_single_field_prompt(
                        template_id=template_id,
                        field_name=result["field_name"],
                        prompt_data={
                            "prompt": result["refined_prompt"],
                            "file_scope": "global",  # Maintain existing scope or default
                            "selected_files": []
                        }
                    )
                    successful_refinements += 1
                    refined_results.append(
                        RefinedPromptResult(
                            field_name=result["field_name"],
                            status="success",
                            refined_prompt=result["refined_prompt"],
                            original_prompt=result["original_prompt"]
                        )
                    )
                except Exception as save_error:
                    failed_refinements += 1
                    refined_results.append(
                        RefinedPromptResult(
                            field_name=result["field_name"],
                            status="failed",
                            error=f"Refinement succeeded but save failed: {str(save_error)}"
                        )
                    )
            else:
                failed_refinements += 1
                refined_results.append(
                    RefinedPromptResult(
                        field_name=result["field_name"],
                        status="failed",
                        error=result.get("error", "Unknown error")
                    )
                )

        return BatchRefinementResponse(
            results=refined_results,
            total_refined=successful_refinements,
            total_failed=failed_refinements
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to refine prompts: {str(e)}"
        )
