"""DOCX style extraction and application tool."""
from typing import Optional
from tools.base import Tool
from tools.docx.models import TextStyle


class DocxStyleExtractor(Tool):
    """
    Extract and apply text styles from Word paragraphs.

    This tool handles the preservation of formatting when working with
    Word templates, ensuring that styles are maintained across
    content updates.
    """

    def __init__(self):
        """Initialize the style extractor."""
        super().__init__()

    def extract_text_style(self, paragraph) -> TextStyle:
        """
        Extract text style from a Word paragraph.

        Args:
            paragraph: A paragraph object from python-docx

        Returns:
            TextStyle object containing the formatting properties
        """
        style = TextStyle()

        # Extract paragraph-level formatting
        para_format = paragraph.paragraph_format

        # Alignment
        if para_format.alignment is not None:
            from docx.enum.text import WD_ALIGN_PARAGRAPH
            alignment_map = {
                WD_ALIGN_PARAGRAPH.LEFT: "LEFT",
                WD_ALIGN_PARAGRAPH.CENTER: "CENTER",
                WD_ALIGN_PARAGRAPH.RIGHT: "RIGHT",
                WD_ALIGN_PARAGRAPH.JUSTIFY: "JUSTIFY",
                WD_ALIGN_PARAGRAPH.DISTRIBUTE: "DISTRIBUTE",
            }
            style.alignment = alignment_map.get(para_format.alignment, "LEFT")

        # Line spacing
        if para_format.line_spacing is not None:
            style.line_spacing = float(para_format.line_spacing)

        # Spacing before/after
        if para_format.space_before is not None:
            style.space_before = float(para_format.space_before.pt)
        if para_format.space_after is not None:
            style.space_after = float(para_format.space_after.pt)

        # Indentation
        if para_format.left_indent is not None:
            style.left_indent = float(para_format.left_indent.pt)
        if para_format.right_indent is not None:
            style.right_indent = float(para_format.right_indent.pt)
        if para_format.first_line_indent is not None:
            style.first_line_indent = float(para_format.first_line_indent.pt)

        # Extract font properties from the first run
        if len(paragraph.runs) > 0:
            run = paragraph.runs[0]
            font = run.font

            # Font name
            if font.name is not None:
                style.font_name = font.name

            # Font size
            if font.size is not None:
                style.font_size = font.size.pt

            # Bold
            if font.bold is not None:
                style.bold = font.bold

            # Italic
            if font.italic is not None:
                style.italic = font.italic

            # Underline
            if font.underline is not None:
                style.underline = bool(font.underline)

            # Color (RGB)
            if font.color.rgb is not None:
                try:
                    rgb = font.color.rgb
                    style.color_rgb = (rgb[0], rgb[1], rgb[2])
                except Exception:
                    # If color extraction fails, continue with None
                    pass

        return style

    def apply_text_style(self, paragraph, content: str, style: TextStyle) -> None:
        """
        Apply text style to a Word paragraph.

        Args:
            paragraph: A paragraph object from python-docx
            content: The text content to set
            style: TextStyle object with formatting properties
        """
        # Clear existing runs
        for run in paragraph.runs:
            run.text = ""

        # Set new content
        paragraph.text = content

        # Apply paragraph-level formatting
        para_format = paragraph.paragraph_format

        if style.alignment:
            from docx.enum.text import WD_ALIGN_PARAGRAPH
            alignment_map = {
                "LEFT": WD_ALIGN_PARAGRAPH.LEFT,
                "CENTER": WD_ALIGN_PARAGRAPH.CENTER,
                "RIGHT": WD_ALIGN_PARAGRAPH.RIGHT,
                "JUSTIFY": WD_ALIGN_PARAGRAPH.JUSTIFY,
                "DISTRIBUTE": WD_ALIGN_PARAGRAPH.DISTRIBUTE,
            }
            if style.alignment in alignment_map:
                para_format.alignment = alignment_map[style.alignment]

        if style.line_spacing is not None:
            para_format.line_spacing = style.line_spacing

        if style.space_before is not None:
            from docx.shared import Pt
            para_format.space_before = Pt(style.space_before)
        if style.space_after is not None:
            from docx.shared import Pt
            para_format.space_after = Pt(style.space_after)

        if style.left_indent is not None:
            from docx.shared import Pt
            para_format.left_indent = Pt(style.left_indent)
        if style.right_indent is not None:
            from docx.shared import Pt
            para_format.right_indent = Pt(style.right_indent)
        if style.first_line_indent is not None:
            from docx.shared import Pt
            para_format.first_line_indent = Pt(style.first_line_indent)

        # Apply font-level formatting to all runs
        for run in paragraph.runs:
            font = run.font

            if style.font_name:
                font.name = style.font_name

            if style.font_size is not None:
                from docx.shared import Pt
                font.size = Pt(style.font_size)

            if style.bold:
                font.bold = style.bold

            if style.italic:
                font.italic = style.italic

            if style.underline:
                font.underline = style.underline

            if style.color_rgb:
                from docx.shared import RGBColor
                font.color.rgb = RGBColor(*style.color_rgb)

    def copy_style_between_paragraphs(self, source_paragraph, target_paragraph) -> None:
        """
        Copy text style from one paragraph to another.

        Args:
            source_paragraph: Paragraph to extract style from
            target_paragraph: Paragraph to apply style to
        """
        style = self.extract_text_style(source_paragraph)
        current_text = target_paragraph.text
        self.apply_text_style(target_paragraph, current_text, style)
