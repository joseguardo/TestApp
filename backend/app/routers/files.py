from fastapi import APIRouter, UploadFile, File, HTTPException
from typing import List
from app.models import FileMetadata, FileUploadResponse
from app.services.file_upload_service import FileUploadService

router = APIRouter(prefix="/api/files", tags=["files"])
file_service = FileUploadService()


@router.post("/upload", response_model=FileUploadResponse)
async def upload_file(file: UploadFile = File(...)):
    """Upload a file to OpenAI and local storage"""
    try:
        # Read file content
        content = await file.read()

        # Upload file
        file_id, permanent_filename = await file_service.upload_file(
            file_content=content,
            filename=file.filename,
            file_type=file.content_type or "application/octet-stream"
        )

        return FileUploadResponse(
            file_id=file_id,
            filename=permanent_filename,
            original_name=file.filename,
            size=len(content),
            message="File uploaded successfully"
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to upload file: {str(e)}")


@router.get("", response_model=List[FileMetadata])
async def list_files():
    """List all uploaded files"""
    try:
        files = file_service.list_files()
        return [FileMetadata(**f) for f in files]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to list files: {str(e)}")


@router.get("/{file_id}", response_model=FileMetadata)
async def get_file(file_id: str):
    """Get file metadata"""
    try:
        metadata = file_service.metadata_service.get_file(file_id)
        if not metadata:
            raise HTTPException(status_code=404, detail="File not found")

        return FileMetadata(**metadata)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get file: {str(e)}")


@router.delete("/{file_id}")
async def delete_file(file_id: str):
    """Delete a file"""
    try:
        await file_service.delete_file(file_id)
        return {"message": "File deleted successfully"}
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to delete file: {str(e)}")
