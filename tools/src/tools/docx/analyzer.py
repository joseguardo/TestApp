"""DOCX template analyzer tool."""
import re
from typing import Optional, Dict
from pathlib import Path
from docx import Document
from tools.base import Tool
from tools.docx.models import (
    Block,
    DocumentFields,
    AutomatableField,
    TemplateAnalysis,
)
from tools.docx.style_extractor import DocxStyleExtractor


class DocxAnalyzer(Tool):
    """
    Analyze DOCX templates to identify automatable fields.

    This tool scans through Word documents looking for paragraphs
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
        self.style_extractor = DocxStyleExtractor()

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

    def _process_paragraph(
        self,
        paragraph,
        para_index: int,
        location_type: str,
        location_info: Dict
    ) -> Optional[AutomatableField]:
        """
        Process a single paragraph to check for template tags.

        Args:
            paragraph: Word paragraph object
            para_index: Zero-based paragraph index
            location_type: Type of location ('body', 'header', 'footer', 'table')
            location_info: Additional location metadata

        Returns:
            AutomatableField if template tag found, None otherwise
        """
        text = paragraph.text
        if not text:
            return None

        # Check for template tag
        parsed = self._parse_template_tag(text)
        if not parsed:
            return None

        # Extract style
        style = self.style_extractor.extract_text_style(paragraph)

        # Create automatable field
        return AutomatableField(
            template=parsed["template"],
            description=parsed["description"],
            example=parsed["example"],
            style=style,
            paragraph_index=para_index,
            location_type=location_type,
            location_info=location_info,
            original_text=text,
        )

    def _process_table(
        self,
        table,
        table_index: int,
        fields: list
    ) -> None:
        """
        Process all cells in a table.

        Args:
            table: Word table object
            table_index: Zero-based table index
            fields: List to append found fields to
        """
        for row_idx, row in enumerate(table.rows):
            for col_idx, cell in enumerate(row.cells):
                for para_idx, paragraph in enumerate(cell.paragraphs):
                    location_info = {
                        "table_index": table_index,
                        "row": row_idx,
                        "col": col_idx,
                        "cell_para_index": para_idx,
                    }
                    field = self._process_paragraph(
                        paragraph,
                        para_idx,
                        "table",
                        location_info
                    )
                    if field:
                        fields.append(field)

    def analyze_template(self, template_path: str) -> TemplateAnalysis:
        """
        Analyze a DOCX template to identify automatable fields.

        Args:
            template_path: Path to the DOCX template file

        Returns:
            TemplateAnalysis object containing all automatable fields
            and generated field definitions

        Raises:
            FileNotFoundError: If template file doesn't exist
            ValueError: If file is not a valid DOCX file

        Example:
            >>> analyzer = DocxAnalyzer()
            >>> analysis = analyzer.analyze_template("template.docx")
            >>> print(f"Found {len(analysis.fields)} automatable fields")
            >>> # Export clean fields for content generation
            >>> with open("fields.json", "w") as f:
            ...     f.write(analysis.document_fields.model_dump_json(indent=2))
        """
        # Validate file path and extension
        path = Path(template_path)

        if path.suffix.lower() != ".docx":
            raise ValueError(f"File must be a .docx file, got: {path.suffix}")

        if not path.exists():
            raise FileNotFoundError(f"Template file not found: {template_path}")

        # Load document
        try:
            doc = Document(template_path)
        except Exception as e:
            raise ValueError(f"Failed to load DOCX file: {str(e)}")

        # Collect all automatable fields
        all_fields = []

        # Process body paragraphs
        for para_idx, paragraph in enumerate(doc.paragraphs):
            location_info = {"para_index": para_idx}
            field = self._process_paragraph(
                paragraph,
                para_idx,
                "body",
                location_info
            )
            if field:
                all_fields.append(field)

        # Process tables
        for table_idx, table in enumerate(doc.tables):
            self._process_table(table, table_idx, all_fields)

        # Process headers
        for section_idx, section in enumerate(doc.sections):
            header = section.header
            for para_idx, paragraph in enumerate(header.paragraphs):
                location_info = {"section_index": section_idx, "para_index": para_idx}
                field = self._process_paragraph(
                    paragraph,
                    para_idx,
                    "header",
                    location_info
                )
                if field:
                    all_fields.append(field)

        # Process footers
        for section_idx, section in enumerate(doc.sections):
            footer = section.footer
            for para_idx, paragraph in enumerate(footer.paragraphs):
                location_info = {"section_index": section_idx, "para_index": para_idx}
                field = self._process_paragraph(
                    paragraph,
                    para_idx,
                    "footer",
                    location_info
                )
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

        document_fields = DocumentFields(items=blocks)

        # Create analysis result
        return TemplateAnalysis(
            template_path=str(path.absolute()),
            fields=all_fields,
            document_fields=document_fields,
        )

    def export_analysis(self, analysis: TemplateAnalysis, output_dir: str) -> Dict[str, str]:
        """
        Export analysis results to JSON files.

        Creates two files:
        - document_fields.json: Clean field definitions for content generation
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
        fields_path = output_path / "document_fields.json"
        with open(fields_path, "w", encoding="utf-8") as f:
            f.write(analysis.document_fields.model_dump_json(indent=2))

        # Export complete analysis
        analysis_path = output_path / "template_analysis.json"
        with open(analysis_path, "w", encoding="utf-8") as f:
            f.write(analysis.model_dump_json(indent=2))

        return {
            "document_fields": str(fields_path),
            "template_analysis": str(analysis_path),
        }
