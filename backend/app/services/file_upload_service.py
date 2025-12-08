import sys
import shutil
from pathlib import Path
from typing import Tuple

# Add tools to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent.parent.parent / "tools" / "src"))

from tools.openai.responses.client import ResponsesClient
from app.services.file_metadata_service import FileMetadataService

# Storage paths
STORAGE_DIR = Path(__file__).parent.parent.parent / "storage"
UPLOADED_FILES_DIR = STORAGE_DIR / "uploaded_files"
FILES_METADATA_FILE = STORAGE_DIR / "files_metadata.json"


class FileUploadService:
    """Handles file uploads to OpenAI and local storage"""

    def __init__(self):
        self.openai_client = ResponsesClient()
        self.metadata_service = FileMetadataService(FILES_METADATA_FILE)
        UPLOADED_FILES_DIR.mkdir(parents=True, exist_ok=True)

    async def upload_file(self, file_content: bytes, filename: str, file_type: str) -> Tuple[str, str]:
        """
        Upload file to OpenAI and store locally

        Returns:
            (file_id, local_filename)
        """
        # Save file temporarily for OpenAI upload
        temp_path = UPLOADED_FILES_DIR / f"temp_{filename}"
        with open(temp_path, 'wb') as f:
            f.write(file_content)

        try:
            # Upload to OpenAI
            file_id = self.openai_client.upload_file(str(temp_path))

            # Rename to permanent filename with file_id
            permanent_filename = f"{file_id}_{filename}"
            permanent_path = UPLOADED_FILES_DIR / permanent_filename
            shutil.move(str(temp_path), str(permanent_path))

            # Save metadata
            self.metadata_service.save_file(
                file_id=file_id,
                filename=permanent_filename,
                original_name=filename,
                size=len(file_content),
                file_type=file_type,
                openai_status="processed"
            )

            return file_id, permanent_filename

        except Exception as e:
            # Cleanup temp file if upload fails
            if temp_path.exists():
                temp_path.unlink()
            raise e

    def get_file_path(self, file_id: str) -> Path:
        """Get local path to uploaded file"""
        metadata = self.metadata_service.get_file(file_id)
        if not metadata:
            raise FileNotFoundError(f"File not found: {file_id}")

        file_path = UPLOADED_FILES_DIR / metadata["filename"]
        if not file_path.exists():
            raise FileNotFoundError(f"File not found on disk: {file_id}")

        return file_path

    async def delete_file(self, file_id: str):
        """Delete file from OpenAI, local storage, and metadata"""
        # Get metadata first
        metadata = self.metadata_service.get_file(file_id)
        if not metadata:
            raise FileNotFoundError(f"File not found: {file_id}")

        # Delete local file
        file_path = UPLOADED_FILES_DIR / metadata["filename"]
        if file_path.exists():
            file_path.unlink()

        # Delete metadata
        self.metadata_service.delete_file(file_id)

        # Note: OpenAI files are automatically deleted after 7 days
        # We don't need to explicitly delete them from OpenAI

    def list_files(self):
        """List all uploaded files"""
        return self.metadata_service.list_files()
