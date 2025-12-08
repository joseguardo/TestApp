import json
from pathlib import Path
from typing import Dict, List, Optional
from datetime import datetime


class FileMetadataService:
    """Manages global file metadata storage"""

    def __init__(self, metadata_file: Path):
        self.metadata_file = metadata_file
        self.metadata_file.parent.mkdir(parents=True, exist_ok=True)
        self._ensure_metadata_file()

    def _ensure_metadata_file(self):
        """Create metadata file if it doesn't exist"""
        if not self.metadata_file.exists():
            self._save_metadata({})

    def _load_metadata(self) -> Dict:
        """Load all metadata from file"""
        with open(self.metadata_file, 'r') as f:
            return json.load(f)

    def _save_metadata(self, data: Dict):
        """Save metadata to file"""
        with open(self.metadata_file, 'w') as f:
            json.dump(data, f, indent=2)

    def save_file(
        self,
        file_id: str,
        filename: str,
        original_name: str,
        size: int,
        file_type: str,
        openai_status: str = "processed"
    ):
        """Save file metadata"""
        metadata = self._load_metadata()

        metadata[file_id] = {
            "file_id": file_id,
            "filename": filename,
            "original_name": original_name,
            "upload_date": datetime.utcnow().isoformat(),
            "size": size,
            "file_type": file_type,
            "openai_status": openai_status
        }

        self._save_metadata(metadata)

    def get_file(self, file_id: str) -> Optional[Dict]:
        """Get specific file metadata"""
        metadata = self._load_metadata()
        return metadata.get(file_id)

    def list_files(self) -> List[Dict]:
        """List all file metadata"""
        metadata = self._load_metadata()
        files = list(metadata.values())
        files.sort(key=lambda x: x.get("upload_date", ""), reverse=True)
        return files

    def delete_file(self, file_id: str) -> bool:
        """Delete file metadata"""
        metadata = self._load_metadata()
        if file_id in metadata:
            del metadata[file_id]
            self._save_metadata(metadata)
            return True
        return False

    def file_exists(self, file_id: str) -> bool:
        """Check if file exists"""
        metadata = self._load_metadata()
        return file_id in metadata
