import sys
import uuid
from pathlib import Path
from typing import List

# Add tools to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent.parent.parent / "tools" / "src"))

from tools.docx import DocxWriter, BlockContent, DocumentContent
from app.models import ContentItem
from app.services.docx_template_service import DocxTemplateService

# Storage paths
STORAGE_DIR = Path(__file__).parent.parent.parent / "storage"
OUTPUTS_DIR = STORAGE_DIR / "outputs"


class DocxGenerationService:
    """Handles DOCX document generation"""

    def __init__(self):
        self.writer = DocxWriter()
        self.template_service = DocxTemplateService()
        OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)

    async def generate_document(
        self,
        template_id: str,
        output_filename: str,
        content_items: List[ContentItem]
    ) -> tuple[str, str]:
        """
        Generate filled document

        Returns:
            (document_id, output_path)
        """
        # Load template and analysis
        template_path = self.template_service.get_template_path(template_id)
        analysis = self.template_service.get_analysis(template_id)

        # Convert content items to DocumentContent
        document_content = DocumentContent(
            items=[
                BlockContent(template=item.template, content=item.content)
                for item in content_items
            ]
        )

        # Generate unique ID for output
        document_id = str(uuid.uuid4())

        # Ensure filename ends with .docx
        if not output_filename.lower().endswith('.docx'):
            output_filename = f"{output_filename}.docx"

        output_path = OUTPUTS_DIR / f"{document_id}_{output_filename}"

        # Fill template
        self.writer.fill_template(
            template_path=str(template_path),
            content=document_content,
            analysis=analysis,
            output_path=str(output_path)
        )

        return document_id, str(output_path)

    def get_output_path(self, document_id: str) -> Path:
        """Find output file by document ID"""
        # Search for file starting with document_id
        for file in OUTPUTS_DIR.glob(f"{document_id}_*"):
            return file

        raise FileNotFoundError(f"Document not found: {document_id}")
