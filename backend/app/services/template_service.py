import sys
import json
import uuid
import re
from pathlib import Path
from typing import Tuple, List, Optional

# Add tools to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent.parent.parent / "tools" / "src"))

from tools.powerpoint import PowerPointAnalyzer, TemplateAnalysis
from app.models import FieldDefinition
from app.services.metadata_service import MetadataService

# Storage paths
STORAGE_DIR = Path(__file__).parent.parent.parent / "storage"
TEMPLATES_DIR = STORAGE_DIR / "templates"
ANALYSES_DIR = STORAGE_DIR / "analyses"
METADATA_FILE = STORAGE_DIR / "templates_metadata.json"


class TemplateService:
    """Handles template upload and analysis"""

    def __init__(self):
        self.analyzer = PowerPointAnalyzer()
        self.metadata_service = MetadataService(METADATA_FILE)
        TEMPLATES_DIR.mkdir(parents=True, exist_ok=True)
        ANALYSES_DIR.mkdir(parents=True, exist_ok=True)

    def _extract_field_name(self, template: str) -> str:
        """Extract field name from template tag"""
        # Template format: <template: field_name, description: ..., example: ...>
        match = re.search(r'<template:\s*([^,>]+)', template)
        if match:
            return match.group(1).strip()
        return template  # Fallback to full template if parsing fails

    async def process_template(self, file_content: bytes, filename: str) -> Tuple[str, List[FieldDefinition], int]:
        """
        Save template, analyze it, and return field definitions

        Returns:
            (template_id, fields, slide_count)
        """
        # Validate file extension
        if not filename.lower().endswith('.pptx'):
            raise ValueError("Only .pptx files are supported")

        # Generate unique ID and save template
        template_id = str(uuid.uuid4())
        template_path = TEMPLATES_DIR / f"{template_id}.pptx"

        with open(template_path, 'wb') as f:
            f.write(file_content)

        # Analyze template
        analysis = self.analyzer.analyze_template(str(template_path))

        # Save analysis
        analysis_path = ANALYSES_DIR / f"{template_id}.json"
        with open(analysis_path, 'w') as f:
            json.dump(analysis.model_dump(), f, indent=2)

        # Extract field definitions
        fields = [
            FieldDefinition(
                name=self._extract_field_name(block.template),
                template=block.template,
                description=block.description,
                example=block.example
            )
            for block in analysis.slide_fields.items
        ]

        # Count slides (from the analyzed presentation)
        unique_slides = len(set(field.slide_index for field in analysis.fields)) if analysis.fields else 0

        return template_id, fields, unique_slides

    def get_analysis(self, template_id: str) -> TemplateAnalysis:
        """Load saved analysis"""
        analysis_path = ANALYSES_DIR / f"{template_id}.json"

        if not analysis_path.exists():
            raise FileNotFoundError(f"Analysis not found for template {template_id}")

        with open(analysis_path, 'r') as f:
            data = json.load(f)

        return TemplateAnalysis(**data)

    def get_template_path(self, template_id: str) -> Path:
        """Get path to template file"""
        template_path = TEMPLATES_DIR / f"{template_id}.pptx"

        if not template_path.exists():
            raise FileNotFoundError(f"Template not found: {template_id}")

        return template_path

    async def save_template_metadata(
        self,
        template_id: str,
        name: str,
        original_filename: str,
        fields: List[FieldDefinition],
        slide_count: int
    ):
        """Save template to library"""
        fields_dict = [field.model_dump() for field in fields]
        self.metadata_service.save_template(
            template_id=template_id,
            name=name,
            original_filename=original_filename,
            fields=fields_dict,
            slide_count=slide_count,
            document_type="pptx"
        )

    def list_saved_templates(self) -> List[dict]:
        """List all saved templates"""
        return self.metadata_service.list_templates()

    def get_saved_template(self, template_id: str) -> Optional[dict]:
        """Get saved template details"""
        return self.metadata_service.get_template(template_id)

    async def delete_template(self, template_id: str):
        """Delete template and all associated files"""
        # Delete metadata
        if not self.metadata_service.delete_template(template_id):
            raise FileNotFoundError(f"Template not found: {template_id}")

        # Delete template file
        template_path = TEMPLATES_DIR / f"{template_id}.pptx"
        if template_path.exists():
            template_path.unlink()

        # Delete analysis file
        analysis_path = ANALYSES_DIR / f"{template_id}.json"
        if analysis_path.exists():
            analysis_path.unlink()
