"""DOCX template writer tool."""
from pathlib import Path
from typing import Union
from docx import Document
from tools.base import Tool
from tools.docx.models import (
    DocumentContent,
    TemplateAnalysis,
)
from tools.docx.style_extractor import DocxStyleExtractor


class DocxWriter(Tool):
    """
    Fill DOCX templates with content while preserving styles.

    This tool takes a template Word file, content data, and template
    analysis, then produces a new Word file with the automatable
    fields filled in, maintaining the original formatting.
    """

    def __init__(self):
        """Initialize the writer."""
        super().__init__()
        self.style_extractor = DocxStyleExtractor()

    def _find_paragraph_in_body(self, doc, target_para_index: int):
        """
        Find a paragraph in the document body by index.

        Args:
            doc: Document object
            target_para_index: Zero-based paragraph index

        Returns:
            Paragraph object or None if not found
        """
        if target_para_index < len(doc.paragraphs):
            return doc.paragraphs[target_para_index]
        return None

    def _find_paragraph_in_table(self, doc, location_info: dict):
        """
        Find a paragraph in a table cell.

        Args:
            doc: Document object
            location_info: Dictionary with table_index, row, col, cell_para_index

        Returns:
            Paragraph object or None if not found
        """
        table_idx = location_info.get("table_index")
        row_idx = location_info.get("row")
        col_idx = location_info.get("col")
        cell_para_idx = location_info.get("cell_para_index")

        if table_idx is None or row_idx is None or col_idx is None or cell_para_idx is None:
            return None

        if table_idx >= len(doc.tables):
            return None

        table = doc.tables[table_idx]

        if row_idx >= len(table.rows):
            return None

        row = table.rows[row_idx]

        if col_idx >= len(row.cells):
            return None

        cell = row.cells[col_idx]

        if cell_para_idx >= len(cell.paragraphs):
            return None

        return cell.paragraphs[cell_para_idx]

    def _find_paragraph_in_header(self, doc, location_info: dict):
        """
        Find a paragraph in a header.

        Args:
            doc: Document object
            location_info: Dictionary with section_index, para_index

        Returns:
            Paragraph object or None if not found
        """
        section_idx = location_info.get("section_index")
        para_idx = location_info.get("para_index")

        if section_idx is None or para_idx is None:
            return None

        if section_idx >= len(doc.sections):
            return None

        section = doc.sections[section_idx]
        header = section.header

        if para_idx >= len(header.paragraphs):
            return None

        return header.paragraphs[para_idx]

    def _find_paragraph_in_footer(self, doc, location_info: dict):
        """
        Find a paragraph in a footer.

        Args:
            doc: Document object
            location_info: Dictionary with section_index, para_index

        Returns:
            Paragraph object or None if not found
        """
        section_idx = location_info.get("section_index")
        para_idx = location_info.get("para_index")

        if section_idx is None or para_idx is None:
            return None

        if section_idx >= len(doc.sections):
            return None

        section = doc.sections[section_idx]
        footer = section.footer

        if para_idx >= len(footer.paragraphs):
            return None

        return footer.paragraphs[para_idx]

    def _find_paragraph(self, doc, field):
        """
        Find a paragraph in the document based on field location.

        Args:
            doc: Document object
            field: AutomatableField with location information

        Returns:
            Paragraph object or None if not found
        """
        location_type = field.location_type
        location_info = field.location_info

        if location_type == "body":
            return self._find_paragraph_in_body(doc, field.paragraph_index)
        elif location_type == "table":
            return self._find_paragraph_in_table(doc, location_info)
        elif location_type == "header":
            return self._find_paragraph_in_header(doc, location_info)
        elif location_type == "footer":
            return self._find_paragraph_in_footer(doc, location_info)

        return None

    def fill_template(
        self,
        template_path: str,
        content: DocumentContent,
        analysis: TemplateAnalysis,
        output_path: str
    ) -> str:
        """
        Fill a DOCX template with content.

        Args:
            template_path: Path to the template DOCX file
            content: DocumentContent with the data to fill
            analysis: TemplateAnalysis from the analyzer tool
            output_path: Path where to save the filled document

        Returns:
            Path to the created output file

        Raises:
            FileNotFoundError: If template file doesn't exist
            ValueError: If content references unknown template fields
            OSError: If output file cannot be written

        Example:
            >>> from tools.docx import DocxWriter, DocumentContent, BlockContent
            >>> writer = DocxWriter()
            >>> # Load analysis from JSON
            >>> with open("template_analysis.json") as f:
            ...     analysis = TemplateAnalysis.model_validate_json(f.read())
            >>> # Create content
            >>> content = DocumentContent(items=[
            ...     BlockContent(template="title", content="My Title"),
            ...     BlockContent(template="body", content="Body text here"),
            ... ])
            >>> output = writer.fill_template(
            ...     "template.docx",
            ...     content,
            ...     analysis,
            ...     "output.docx"
            ... )
        """
        # Validate template exists
        template_file = Path(template_path)
        if not template_file.exists():
            raise FileNotFoundError(f"Template file not found: {template_path}")

        # Load document
        try:
            doc = Document(template_path)
        except Exception as e:
            raise ValueError(f"Failed to load DOCX file: {str(e)}")

        # Create a mapping of template names to content
        content_map = {item.template: item.content for item in content.items}

        # Track which content items were used
        used_templates = set()

        # Iterate through all automatable fields
        for field in analysis.fields:
            template_name = field.template

            # Check if we have content for this field
            if template_name not in content_map:
                # Skip fields without content (they'll keep their template tag)
                continue

            # Get the content
            new_content = content_map[template_name]
            used_templates.add(template_name)

            # Find the paragraph
            paragraph = self._find_paragraph(doc, field)

            if not paragraph:
                raise ValueError(
                    f"Paragraph for field '{template_name}' not found at "
                    f"{field.location_type} location"
                )

            # Apply the content with style
            try:
                self.style_extractor.apply_text_style(paragraph, new_content, field.style)
            except Exception as e:
                # If we can't apply style, try to just set the text
                paragraph.text = new_content

        # Check for unused content (potential errors in template names)
        unused = set(content_map.keys()) - used_templates
        if unused:
            import warnings
            warnings.warn(
                f"The following template names in content were not found in analysis: {unused}. "
                f"Check for typos or missing template tags."
            )

        # Save the output
        output_file = Path(output_path)
        output_file.parent.mkdir(parents=True, exist_ok=True)

        try:
            doc.save(str(output_file))
        except Exception as e:
            raise OSError(f"Failed to save output file: {str(e)}")

        return str(output_file.absolute())

    def fill_template_from_files(
        self,
        template_path: str,
        content_json_path: str,
        analysis_json_path: str,
        output_path: str
    ) -> str:
        """
        Fill a template using JSON files for content and analysis.

        This is a convenience method that loads the content and analysis
        from JSON files before calling fill_template.

        Args:
            template_path: Path to the template DOCX file
            content_json_path: Path to JSON file with DocumentContent
            analysis_json_path: Path to JSON file with TemplateAnalysis
            output_path: Path where to save the filled document

        Returns:
            Path to the created output file

        Raises:
            FileNotFoundError: If any input file doesn't exist
            ValueError: If JSON files are invalid
        """
        import json

        # Load content
        content_file = Path(content_json_path)
        if not content_file.exists():
            raise FileNotFoundError(f"Content file not found: {content_json_path}")

        with open(content_file, "r", encoding="utf-8") as f:
            content_data = json.load(f)
            content = DocumentContent.model_validate(content_data)

        # Load analysis
        analysis_file = Path(analysis_json_path)
        if not analysis_file.exists():
            raise FileNotFoundError(f"Analysis file not found: {analysis_json_path}")

        with open(analysis_file, "r", encoding="utf-8") as f:
            analysis_data = json.load(f)
            analysis = TemplateAnalysis.model_validate(analysis_data)

        # Fill the template
        return self.fill_template(template_path, content, analysis, output_path)
