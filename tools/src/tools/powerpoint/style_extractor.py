"""PowerPoint style extraction and application tool."""
from typing import Optional
from tools.base import Tool
from tools.powerpoint.models import TextStyle


class PowerPointStyleExtractor(Tool):
    """
    Extract and apply text styles from PowerPoint shapes.

    This tool handles the preservation of formatting when working with
    PowerPoint templates, ensuring that styles are maintained across
    content updates.
    """

    def __init__(self):
        """Initialize the style extractor."""
        super().__init__()

    def extract_text_style(self, shape) -> TextStyle:
        """
        Extract text style from a PowerPoint shape.

        Args:
            shape: A shape object from python-pptx with text_frame

        Returns:
            TextStyle object containing the formatting properties

        Raises:
            ValueError: If shape doesn't have text_frame
        """
        if not hasattr(shape, "text_frame") or shape.text_frame is None:
            raise ValueError(f"Shape '{shape.name}' does not have a text_frame")

        text_frame = shape.text_frame

        # Default values
        style = TextStyle()

        # Extract from the first paragraph and first run if they exist
        if len(text_frame.paragraphs) > 0:
            paragraph = text_frame.paragraphs[0]

            # Extract alignment
            if paragraph.alignment is not None:
                from pptx.enum.text import PP_ALIGN
                alignment_map = {
                    PP_ALIGN.LEFT: "LEFT",
                    PP_ALIGN.CENTER: "CENTER",
                    PP_ALIGN.RIGHT: "RIGHT",
                    PP_ALIGN.JUSTIFY: "JUSTIFY",
                }
                style.alignment = alignment_map.get(paragraph.alignment, "LEFT")

            # Extract line spacing if set
            if paragraph.line_spacing is not None:
                style.line_spacing = float(paragraph.line_spacing)

            # Extract font properties from the first run
            if len(paragraph.runs) > 0:
                run = paragraph.runs[0]
                font = run.font

                # Font name
                if font.name is not None:
                    style.font_name = font.name

                # Font size (convert from EMU to points)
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
                if font.color.type is not None:
                    try:
                        from pptx.enum.dml import MSO_COLOR_TYPE
                        if font.color.type == MSO_COLOR_TYPE.RGB:
                            rgb = font.color.rgb
                            style.color_rgb = (rgb[0], rgb[1], rgb[2])
                    except Exception:
                        # If color extraction fails, continue with None
                        pass

        return style

    def apply_text_style(self, shape, content: str, style: TextStyle) -> None:
        """
        Apply text style to a PowerPoint shape.

        Args:
            shape: A shape object from python-pptx with text_frame
            content: The text content to set
            style: TextStyle object with formatting properties

        Raises:
            ValueError: If shape doesn't have text_frame
        """
        if not hasattr(shape, "text_frame") or shape.text_frame is None:
            raise ValueError(f"Shape '{shape.name}' does not have a text_frame")

        text_frame = shape.text_frame

        # Clear existing content
        text_frame.clear()

        # Add content as a new paragraph
        paragraph = text_frame.paragraphs[0]
        paragraph.text = content

        # Apply paragraph-level formatting
        if style.alignment:
            from pptx.enum.text import PP_ALIGN
            alignment_map = {
                "LEFT": PP_ALIGN.LEFT,
                "CENTER": PP_ALIGN.CENTER,
                "RIGHT": PP_ALIGN.RIGHT,
                "JUSTIFY": PP_ALIGN.JUSTIFY,
            }
            if style.alignment in alignment_map:
                paragraph.alignment = alignment_map[style.alignment]

        if style.line_spacing is not None:
            paragraph.line_spacing = style.line_spacing

        # Apply font-level formatting to all runs
        for run in paragraph.runs:
            font = run.font

            if style.font_name:
                font.name = style.font_name

            if style.font_size is not None:
                from pptx.util import Pt
                font.size = Pt(style.font_size)

            if style.bold:
                font.bold = style.bold

            if style.italic:
                font.italic = style.italic

            if style.underline:
                font.underline = style.underline

            if style.color_rgb:
                from pptx.dml.color import RGBColor
                font.color.rgb = RGBColor(*style.color_rgb)

    def copy_style_between_shapes(self, source_shape, target_shape) -> None:
        """
        Copy text style from one shape to another.

        Args:
            source_shape: Shape to extract style from
            target_shape: Shape to apply style to

        Raises:
            ValueError: If shapes don't have text_frame
        """
        style = self.extract_text_style(source_shape)
        # Get current text from target
        current_text = target_shape.text if hasattr(target_shape, "text") else ""
        self.apply_text_style(target_shape, current_text, style)
