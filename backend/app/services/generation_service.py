import sys
import uuid
from pathlib import Path
from typing import List

# Add tools to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent.parent.parent / "tools" / "src"))

from tools.powerpoint import PowerPointWriter, SlideContent, BlockContent
from app.models import ContentItem
from app.services.template_service import TemplateService

# Storage paths
STORAGE_DIR = Path(__file__).parent.parent.parent / "storage"
OUTPUTS_DIR = STORAGE_DIR / "outputs"


class GenerationService:
    """Handles presentation generation"""

    def __init__(self):
        self.writer = PowerPointWriter()
        self.template_service = TemplateService()
        OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)

    async def generate_presentation(
        self,
        template_id: str,
        output_filename: str,
        content_items: List[ContentItem]
    ) -> tuple[str, str]:
        """
        Generate filled presentation

        Returns:
            (presentation_id, output_path)
        """
        # Load template and analysis
        template_path = self.template_service.get_template_path(template_id)
        analysis = self.template_service.get_analysis(template_id)

        # Convert content items to SlideContent
        slide_content = SlideContent(
            items=[
                BlockContent(template=item.template, content=item.content)
                for item in content_items
            ]
        )

        # Generate unique ID for output
        presentation_id = str(uuid.uuid4())

        # Ensure filename ends with .pptx
        if not output_filename.lower().endswith('.pptx'):
            output_filename = f"{output_filename}.pptx"

        output_path = OUTPUTS_DIR / f"{presentation_id}_{output_filename}"

        # Fill template
        self.writer.fill_template(
            template_path=str(template_path),
            content=slide_content,
            analysis=analysis,
            output_path=str(output_path)
        )

        return presentation_id, str(output_path)

    def get_output_path(self, presentation_id: str) -> Path:
        """Find output file by presentation ID"""
        # Search for file starting with presentation_id
        for file in OUTPUTS_DIR.glob(f"{presentation_id}_*"):
            return file

        raise FileNotFoundError(f"Presentation not found: {presentation_id}")
