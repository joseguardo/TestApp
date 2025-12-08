"""PowerPoint template analyzer tool."""
import re
from typing import Optional, Dict
from pathlib import Path
from pptx import Presentation
from tools.base import Tool
from tools.powerpoint.models import (
    Block,
    SlideFields,
    AutomatableField,
    TemplateAnalysis,
)
from tools.powerpoint.style_extractor import PowerPointStyleExtractor


class PowerPointAnalyzer(Tool):
    """
    Analyze PowerPoint templates to identify automatable fields.

    This tool scans through PowerPoint presentations looking for shapes
    with text containing template tags in the format:
    <template: field_name, description: text, example: text>

    It extracts field definitions and their associated styles for later
    content generation and filling.
    """

    # Regex pattern to match template tags
    # Format: <template: name, description: text, example: text>
    TEMPLATE_PATTERN = re.compile(
        r'<template:\s*([^,>]+)'  # Required: template name
        r'(?:,\s*description:\s*([^,>]+))?'  # Optional: description
        r'(?:,\s*example:\s*([^>]+))?'  # Optional: example
        r'>',
        re.IGNORECASE
    )

    def __init__(self):
        """Initialize the analyzer."""
        super().__init__()
        self.style_extractor = PowerPointStyleExtractor()

    def _parse_template_tag(self, text: str) -> Optional[Dict[str, str]]:
        """
        Parse a template tag from text.

        Args:
            text: Text that may contain a template tag

        Returns:
            Dictionary with 'template', 'description', 'example' keys,
            or None if no template tag found
        """
        match = self.TEMPLATE_PATTERN.search(text)
        if not match:
            return None

        template_name = match.group(1).strip()
        description = match.group(2).strip() if match.group(2) else None
        example = match.group(3).strip() if match.group(3) else None

        return {
            "template": template_name,
            "description": description,
            "example": example,
        }

    def _extract_text_from_shape(self, shape) -> Optional[str]:
        """
        Extract text from a shape, handling different shape types.

        Args:
            shape: PowerPoint shape object

        Returns:
            Text content or None if shape has no text
        """
        # Handle shapes with text_frame
        if hasattr(shape, "text_frame") and shape.text_frame:
            return shape.text_frame.text

        # Handle shapes with text property
        if hasattr(shape, "text"):
            return shape.text

        # Handle table shapes
        if hasattr(shape, "has_table") and shape.has_table:
            texts = []
            for row in shape.table.rows:
                for cell in row.cells:
                    if cell.text:
                        texts.append(cell.text)
            return " ".join(texts) if texts else None

        return None

    def _process_shape(
        self,
        shape,
        slide_index: int,
        shape_index: int
    ) -> Optional[AutomatableField]:
        """
        Process a single shape to check for template tags.

        Args:
            shape: PowerPoint shape object
            slide_index: Zero-based slide index
            shape_index: Shape index within the slide

        Returns:
            AutomatableField if template tag found, None otherwise
        """
        # Extract text from shape
        text = self._extract_text_from_shape(shape)
        if not text:
            return None

        # Check for template tag
        parsed = self._parse_template_tag(text)
        if not parsed:
            return None

        # Extract style
        try:
            style = self.style_extractor.extract_text_style(shape)
        except ValueError:
            # If we can't extract style, create a default one
            from tools.powerpoint.models import TextStyle
            style = TextStyle()

        # Create automatable field
        return AutomatableField(
            template=parsed["template"],
            description=parsed["description"],
            example=parsed["example"],
            style=style,
            slide_index=slide_index,
            shape_index=shape_index,
            shape_name=shape.name,
            original_text=text,
        )

    def _process_grouped_shapes(
        self,
        group_shape,
        slide_index: int,
        fields: list
    ) -> None:
        """
        Recursively process shapes within a group.

        Args:
            group_shape: GroupShape object
            slide_index: Zero-based slide index
            fields: List to append found fields to
        """
        if not hasattr(group_shape, "shapes"):
            return

        for shape_index, shape in enumerate(group_shape.shapes):
            # Check if this is another group
            if hasattr(shape, "shapes"):
                self._process_grouped_shapes(shape, slide_index, fields)
            else:
                field = self._process_shape(shape, slide_index, shape_index)
                if field:
                    fields.append(field)

    def analyze_template(self, template_path: str) -> TemplateAnalysis:
        """
        Analyze a PowerPoint template to identify automatable fields.

        Args:
            template_path: Path to the PowerPoint template file

        Returns:
            TemplateAnalysis object containing all automatable fields
            and generated field definitions

        Raises:
            FileNotFoundError: If template file doesn't exist
            ValueError: If file is not a valid PowerPoint file

        Example:
            >>> analyzer = PowerPointAnalyzer()
            >>> analysis = analyzer.analyze_template("template.pptx")
            >>> print(f"Found {len(analysis.fields)} automatable fields")
            >>> # Export clean fields for content generation
            >>> with open("fields.json", "w") as f:
            ...     f.write(analysis.slide_fields.model_dump_json(indent=2))
        """
        # Validate file path and extension
        path = Path(template_path)

        if path.suffix.lower() != ".pptx":
            raise ValueError(f"File must be a .pptx file, got: {path.suffix}")

        if not path.exists():
            raise FileNotFoundError(f"Template file not found: {template_path}")

        # Load presentation
        try:
            prs = Presentation(template_path)
        except Exception as e:
            raise ValueError(f"Failed to load PowerPoint file: {str(e)}")

        # Collect all automatable fields
        all_fields = []

        # Iterate through slides
        for slide_index, slide in enumerate(prs.slides):
            # Iterate through shapes
            for shape_index, shape in enumerate(slide.shapes):
                # Check if this is a group shape
                if hasattr(shape, "shapes"):
                    self._process_grouped_shapes(shape, slide_index, all_fields)
                else:
                    field = self._process_shape(shape, slide_index, shape_index)
                    if field:
                        all_fields.append(field)

        # Generate clean Block objects for content generation
        blocks = [
            Block(
                template=field.template,
                description=field.description,
                example=field.example,
            )
            for field in all_fields
        ]

        slide_fields = SlideFields(items=blocks)

        # Create analysis result
        return TemplateAnalysis(
            template_path=str(path.absolute()),
            fields=all_fields,
            slide_fields=slide_fields,
        )

    def export_analysis(self, analysis: TemplateAnalysis, output_dir: str) -> Dict[str, str]:
        """
        Export analysis results to JSON files.

        Creates two files:
        - slide_fields.json: Clean field definitions for content generation
        - template_analysis.json: Complete analysis with styles for writer

        Args:
            analysis: TemplateAnalysis object
            output_dir: Directory to save JSON files

        Returns:
            Dictionary with paths to created files

        Raises:
            OSError: If directory creation or file writing fails
        """
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)

        # Export clean fields
        fields_path = output_path / "slide_fields.json"
        with open(fields_path, "w", encoding="utf-8") as f:
            f.write(analysis.slide_fields.model_dump_json(indent=2))

        # Export complete analysis
        analysis_path = output_path / "template_analysis.json"
        with open(analysis_path, "w", encoding="utf-8") as f:
            f.write(analysis.model_dump_json(indent=2))

        return {
            "slide_fields": str(fields_path),
            "template_analysis": str(analysis_path),
        }
