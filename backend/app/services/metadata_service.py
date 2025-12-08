import json
from pathlib import Path
from typing import Dict, List, Optional
from datetime import datetime


class MetadataService:
    """Manages template metadata storage"""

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

    def save_template(
        self,
        template_id: str,
        name: str,
        original_filename: str,
        fields: List[Dict],
        slide_count: int,
        document_type: str = "pptx"
    ):
        """Save template metadata"""
        metadata = self._load_metadata()

        metadata[template_id] = {
            "id": template_id,
            "name": name,
            "original_filename": original_filename,
            "upload_date": datetime.utcnow().isoformat(),
            "fields_count": len(fields),
            "slide_count": slide_count,
            "fields": fields,
            "document_type": document_type
        }

        self._save_metadata(metadata)

    def get_template(self, template_id: str) -> Optional[Dict]:
        """Get specific template metadata"""
        metadata = self._load_metadata()
        return metadata.get(template_id)

    def list_templates(self) -> List[Dict]:
        """List all template metadata"""
        metadata = self._load_metadata()
        # Return sorted by upload date (newest first)
        templates = list(metadata.values())
        templates.sort(key=lambda x: x.get("upload_date", ""), reverse=True)
        return templates

    def delete_template(self, template_id: str) -> bool:
        """Delete template metadata"""
        metadata = self._load_metadata()
        if template_id in metadata:
            del metadata[template_id]
            self._save_metadata(metadata)
            return True
        return False

    def template_exists(self, template_id: str) -> bool:
        """Check if template exists"""
        metadata = self._load_metadata()
        return template_id in metadata

    def save_field_prompts(self, template_id: str, prompts: Dict[str, Dict], auto_generated: bool = False):
        """Save field prompts for a template"""
        metadata = self._load_metadata()
        if template_id not in metadata:
            raise ValueError(f"Template not found: {template_id}")

        metadata[template_id]["field_prompts"] = prompts
        metadata[template_id]["prompts_auto_generated"] = auto_generated
        self._save_metadata(metadata)

    def get_field_prompts(self, template_id: str) -> Optional[Dict]:
        """Get field prompts for a template"""
        metadata = self._load_metadata()
        template = metadata.get(template_id)
        if not template:
            return None
        return template.get("field_prompts", {})

    def is_prompts_auto_generated(self, template_id: str) -> bool:
        """Check if prompts were auto-generated for a template"""
        metadata = self._load_metadata()
        template = metadata.get(template_id)
        if not template:
            return False
        return template.get("prompts_auto_generated", False)

    def update_single_field_prompt(self, template_id: str, field_name: str, prompt_data: Dict):
        """Update prompt for a single field"""
        metadata = self._load_metadata()
        if template_id not in metadata:
            raise ValueError(f"Template not found: {template_id}")

        if "field_prompts" not in metadata[template_id]:
            metadata[template_id]["field_prompts"] = {}

        metadata[template_id]["field_prompts"][field_name] = prompt_data
        self._save_metadata(metadata)
