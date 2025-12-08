from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
from app.models import GenerateRequest, GenerateResponse
from app.services.generation_service import GenerationService
from app.services.docx_generation_service import DocxGenerationService
from app.services.template_service import TemplateService

router = APIRouter(prefix="/api/presentations", tags=["presentations"])
generation_service = GenerationService()
docx_generation_service = DocxGenerationService()
template_service = TemplateService()


@router.post("/generate", response_model=GenerateResponse)
async def generate_presentation(request: GenerateRequest):
    """Generate a filled document from template and content"""
    try:
        # Get template metadata to determine document type
        template = template_service.get_saved_template(request.template_id)
        if not template:
            raise FileNotFoundError(f"Template not found: {request.template_id}")

        doc_type = template.get('document_type', 'pptx')

        # Use appropriate service based on document type
        if doc_type == 'docx':
            document_id, output_path = await docx_generation_service.generate_document(
                template_id=request.template_id,
                output_filename=request.output_filename,
                content_items=request.content
            )
        else:
            document_id, output_path = await generation_service.generate_presentation(
                template_id=request.template_id,
                output_filename=request.output_filename,
                content_items=request.content
            )

        # Extract filename from path
        filename = output_path.split('/')[-1].split('_', 1)[1]  # Remove UUID prefix

        return GenerateResponse(
            presentation_id=document_id,
            download_url=f"/api/presentations/download/{document_id}",
            filename=filename
        )

    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate document: {str(e)}")


@router.get("/download/{presentation_id}")
async def download_presentation(presentation_id: str):
    """Download a generated document"""
    try:
        # Try PowerPoint first, then DOCX
        try:
            output_path = generation_service.get_output_path(presentation_id)
            media_type = "application/vnd.openxmlformats-officedocument.presentationml.presentation"
        except FileNotFoundError:
            output_path = docx_generation_service.get_output_path(presentation_id)
            media_type = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"

        # Extract filename without UUID prefix
        filename = output_path.name.split('_', 1)[1]

        return FileResponse(
            path=str(output_path),
            filename=filename,
            media_type=media_type
        )

    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to download document: {str(e)}")
