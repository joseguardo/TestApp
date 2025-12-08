"""PowerPoint template writer tool."""
from pathlib import Path
from typing import Union
from pptx import Presentation
from tools.base import Tool
from tools.powerpoint.models import (
    SlideContent,
    TemplateAnalysis,
)
from tools.powerpoint.style_extractor import PowerPointStyleExtractor


class PowerPointWriter(Tool):
    """
    Fill PowerPoint templates with content while preserving styles.

    This tool takes a template PowerPoint file, content data, and template
    analysis, then produces a new PowerPoint file with the automatable
    fields filled in, maintaining the original formatting.
    """

    def __init__(self):
        """Initialize the writer."""
        super().__init__()
        self.style_extractor = PowerPointStyleExtractor()

    def _find_shape_by_indices(self, slide, slide_index: int, shape_index: int, shape_name: str):
        """
        Find a shape in a slide by its indices.

        Args:
            slide: PowerPoint slide object
            slide_index: Expected slide index (for validation)
            shape_index: Shape index within the slide
            shape_name: Name of the shape (for verification)

        Returns:
            Shape object or None if not found

        Note:
            This method tries to find the shape by index first, then
            falls back to searching by name if the index doesn't match.
        """
        # Try to get by index
        if shape_index < len(slide.shapes):
            shape = slide.shapes[shape_index]
            # Verify by name
            if shape.name == shape_name:
                return shape

        # Fallback: search by name
        for shape in slide.shapes:
            if shape.name == shape_name:
                return shape

        return None

    def _find_shape_in_group(self, group_shape, shape_name: str):
        """
        Recursively search for a shape in a group by name.

        Args:
            group_shape: GroupShape object
            shape_name: Name of the shape to find

        Returns:
            Shape object or None if not found
        """
        if not hasattr(group_shape, "shapes"):
            return None

        for shape in group_shape.shapes:
            if shape.name == shape_name:
                return shape
            # Recursively search in nested groups
            if hasattr(shape, "shapes"):
                found = self._find_shape_in_group(shape, shape_name)
                if found:
                    return found

        return None

    def _find_shape(self, slide, slide_index: int, shape_index: int, shape_name: str):
        """
        Find a shape in a slide, including shapes in groups.

        Args:
            slide: PowerPoint slide object
            slide_index: Expected slide index (for validation)
            shape_index: Shape index within the slide
            shape_name: Name of the shape

        Returns:
            Shape object or None if not found
        """
        # First try direct lookup
        shape = self._find_shape_by_indices(slide, slide_index, shape_index, shape_name)
        if shape:
            return shape

        # Search in all shapes including groups
        for shape in slide.shapes:
            if shape.name == shape_name:
                return shape
            # Search in groups
            if hasattr(shape, "shapes"):
                found = self._find_shape_in_group(shape, shape_name)
                if found:
                    return found

        return None

    def fill_template(
        self,
        template_path: str,
        content: SlideContent,
        analysis: TemplateAnalysis,
        output_path: str
    ) -> str:
        """
        Fill a PowerPoint template with content.

        Args:
            template_path: Path to the template PPTX file
            content: SlideContent with the data to fill
            analysis: TemplateAnalysis from the analyzer tool
            output_path: Path where to save the filled presentation

        Returns:
            Path to the created output file

        Raises:
            FileNotFoundError: If template file doesn't exist
            ValueError: If content references unknown template fields
            OSError: If output file cannot be written

        Example:
            >>> from tools.powerpoint import PowerPointWriter, SlideContent, BlockContent
            >>> writer = PowerPointWriter()
            >>> # Load analysis from JSON
            >>> with open("template_analysis.json") as f:
            ...     analysis = TemplateAnalysis.model_validate_json(f.read())
            >>> # Create content
            >>> content = SlideContent(items=[
            ...     BlockContent(template="title", content="My Title"),
            ...     BlockContent(template="body", content="Body text here"),
            ... ])
            >>> output = writer.fill_template(
            ...     "template.pptx",
            ...     content,
            ...     analysis,
            ...     "output.pptx"
            ... )
        """
        # Validate template exists
        template_file = Path(template_path)
        if not template_file.exists():
            raise FileNotFoundError(f"Template file not found: {template_path}")

        # Load presentation
        try:
            prs = Presentation(template_path)
        except Exception as e:
            raise ValueError(f"Failed to load PowerPoint file: {str(e)}")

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

            # Find the slide
            if field.slide_index >= len(prs.slides):
                raise ValueError(
                    f"Slide index {field.slide_index} out of range "
                    f"(presentation has {len(prs.slides)} slides)"
                )

            slide = prs.slides[field.slide_index]

            # Find the shape
            shape = self._find_shape(
                slide,
                field.slide_index,
                field.shape_index,
                field.shape_name
            )

            if not shape:
                raise ValueError(
                    f"Shape '{field.shape_name}' not found on slide {field.slide_index}"
                )

            # Apply the content with style
            try:
                self.style_extractor.apply_text_style(shape, new_content, field.style)
            except ValueError as e:
                # If we can't apply style, try to just set the text
                if hasattr(shape, "text_frame"):
                    shape.text_frame.text = new_content
                elif hasattr(shape, "text"):
                    shape.text = new_content
                else:
                    raise ValueError(
                        f"Cannot set text for shape '{field.shape_name}': {str(e)}"
                    )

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
            prs.save(str(output_file))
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
            template_path: Path to the template PPTX file
            content_json_path: Path to JSON file with SlideContent
            analysis_json_path: Path to JSON file with TemplateAnalysis
            output_path: Path where to save the filled presentation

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
            content = SlideContent.model_validate(content_data)

        # Load analysis
        analysis_file = Path(analysis_json_path)
        if not analysis_file.exists():
            raise FileNotFoundError(f"Analysis file not found: {analysis_json_path}")

        with open(analysis_file, "r", encoding="utf-8") as f:
            analysis_data = json.load(f)
            analysis = TemplateAnalysis.model_validate(analysis_data)

        # Fill the template
        return self.fill_template(template_path, content, analysis, output_path)
