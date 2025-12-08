"""Integration tests for PowerPoint writer."""
import json
import pytest
from pathlib import Path
from pptx import Presentation
from tools.powerpoint.analyzer import PowerPointAnalyzer
from tools.powerpoint.writer import PowerPointWriter
from tools.powerpoint.models import SlideContent, BlockContent


# Get the fixtures directory
FIXTURES_DIR = Path(__file__).parent / "fixtures"
SIMPLE_TEMPLATE = FIXTURES_DIR / "simple_template.pptx"
COMPLEX_TEMPLATE = FIXTURES_DIR / "complex_template.pptx"


class TestPowerPointWriter:
    """Test suite for PowerPointWriter."""

    def test_writer_initialization(self):
        """Test that writer initializes correctly."""
        writer = PowerPointWriter()
        assert writer is not None
        assert writer.style_extractor is not None

    def test_fill_simple_template(self, tmp_path):
        """Test filling a simple template with content."""
        # First analyze the template
        analyzer = PowerPointAnalyzer()
        analysis = analyzer.analyze_template(str(SIMPLE_TEMPLATE))

        # Create content
        content = SlideContent(items=[
            BlockContent(
                template="title",
                content="My Presentation Title"
            ),
            BlockContent(
                template="subtitle",
                content="Subtitle Line"
            ),
            BlockContent(
                template="section_title",
                content="Introduction"
            ),
            BlockContent(
                template="body_text",
                content="This is the body text of my presentation. It contains important information."
            ),
        ])

        # Fill the template
        writer = PowerPointWriter()
        output_path = tmp_path / "filled_simple.pptx"
        result_path = writer.fill_template(
            str(SIMPLE_TEMPLATE),
            content,
            analysis,
            str(output_path)
        )

        # Verify output file was created
        assert Path(result_path).exists()

        # Load the output and verify content was inserted
        prs = Presentation(result_path)

        # Check slide 1
        slide1 = prs.slides[0]
        slide1_texts = [shape.text for shape in slide1.shapes if hasattr(shape, "text")]
        assert "My Presentation Title" in slide1_texts
        assert "Subtitle Line" in slide1_texts

        # Check slide 2
        slide2 = prs.slides[1]
        slide2_texts = [shape.text for shape in slide2.shapes if hasattr(shape, "text")]
        assert "Introduction" in slide2_texts
        # Check if the body text is in any of the shapes (substring match)
        assert any("This is the body text" in text for text in slide2_texts)

    def test_fill_complex_template_preserves_styles(self, tmp_path):
        """Test that filling preserves different styles."""
        # Analyze template
        analyzer = PowerPointAnalyzer()
        analysis = analyzer.analyze_template(str(COMPLEX_TEMPLATE))

        # Create content
        content = SlideContent(items=[
            BlockContent(
                template="main_title",
                content="Strategic Plan 2025"
            ),
            BlockContent(
                template="date_info",
                content="January 15, 2025"
            ),
            BlockContent(
                template="author",
                content="John Doe, CEO"
            ),
        ])

        # Fill template
        writer = PowerPointWriter()
        output_path = tmp_path / "filled_complex.pptx"
        result_path = writer.fill_template(
            str(COMPLEX_TEMPLATE),
            content,
            analysis,
            str(output_path)
        )

        # Load output and verify styles
        prs = Presentation(result_path)
        slide = prs.slides[0]

        # Find shapes by content
        shapes_dict = {}
        for shape in slide.shapes:
            if hasattr(shape, "text"):
                shapes_dict[shape.text] = shape

        # Verify main_title style (Red, bold, Arial 40pt)
        if "Strategic Plan 2025" in shapes_dict:
            title_shape = shapes_dict["Strategic Plan 2025"]
            if hasattr(title_shape, "text_frame") and len(title_shape.text_frame.paragraphs) > 0:
                para = title_shape.text_frame.paragraphs[0]
                if len(para.runs) > 0:
                    font = para.runs[0].font
                    assert font.name == "Arial"
                    assert font.bold is True
                    assert font.size.pt == 40
                    # Check color (RGB)
                    if font.color.rgb:
                        assert font.color.rgb == (192, 0, 0)

        # Verify date_info style (Blue, italic, Calibri 20pt)
        if "January 15, 2025" in shapes_dict:
            date_shape = shapes_dict["January 15, 2025"]
            if hasattr(date_shape, "text_frame") and len(date_shape.text_frame.paragraphs) > 0:
                para = date_shape.text_frame.paragraphs[0]
                if len(para.runs) > 0:
                    font = para.runs[0].font
                    assert font.name == "Calibri"
                    assert font.italic is True
                    assert font.size.pt == 20

        # Verify author style (Green, underlined, Times New Roman 16pt)
        if "John Doe, CEO" in shapes_dict:
            author_shape = shapes_dict["John Doe, CEO"]
            if hasattr(author_shape, "text_frame") and len(author_shape.text_frame.paragraphs) > 0:
                para = author_shape.text_frame.paragraphs[0]
                if len(para.runs) > 0:
                    font = para.runs[0].font
                    assert font.name == "Times New Roman"
                    assert font.underline is True
                    assert font.size.pt == 16

    def test_fill_partial_content(self, tmp_path):
        """Test filling only some fields leaves others with template tags."""
        # Analyze template
        analyzer = PowerPointAnalyzer()
        analysis = analyzer.analyze_template(str(SIMPLE_TEMPLATE))

        # Create content for only 2 fields
        content = SlideContent(items=[
            BlockContent(
                template="title",
                content="Only Title Filled"
            ),
            BlockContent(
                template="body_text",
                content="Only body filled"
            ),
        ])

        # Fill template
        writer = PowerPointWriter()
        output_path = tmp_path / "partial_fill.pptx"
        result_path = writer.fill_template(
            str(SIMPLE_TEMPLATE),
            content,
            analysis,
            str(output_path)
        )

        # Load output
        prs = Presentation(result_path)

        # Slide 1
        slide1_texts = [shape.text for shape in prs.slides[0].shapes if hasattr(shape, "text")]
        assert "Only Title Filled" in slide1_texts
        # Subtitle should still have template tag
        assert any("<template:" in text for text in slide1_texts)

        # Slide 2
        slide2_texts = [shape.text for shape in prs.slides[1].shapes if hasattr(shape, "text")]
        assert "Only body filled" in slide2_texts
        # section_title should still have template tag
        assert any("<template:" in text for text in slide2_texts)

    def test_fill_with_nonexistent_field_warns(self, tmp_path):
        """Test that filling with unknown field names produces a warning."""
        # Analyze template
        analyzer = PowerPointAnalyzer()
        analysis = analyzer.analyze_template(str(SIMPLE_TEMPLATE))

        # Create content with a field that doesn't exist
        content = SlideContent(items=[
            BlockContent(
                template="title",
                content="Valid Field"
            ),
            BlockContent(
                template="nonexistent_field",
                content="This field doesn't exist"
            ),
        ])

        # Fill template - should warn but not fail
        writer = PowerPointWriter()
        output_path = tmp_path / "warning_test.pptx"

        with pytest.warns(UserWarning, match="not found in analysis"):
            result_path = writer.fill_template(
                str(SIMPLE_TEMPLATE),
                content,
                analysis,
                str(output_path)
            )

        # File should still be created
        assert Path(result_path).exists()

    def test_fill_from_json_files(self, tmp_path):
        """Test filling from JSON files."""
        # Analyze and export
        analyzer = PowerPointAnalyzer()
        analysis = analyzer.analyze_template(str(SIMPLE_TEMPLATE))
        exported = analyzer.export_analysis(analysis, str(tmp_path))

        # Create content JSON
        content = SlideContent(items=[
            BlockContent(template="title", content="From JSON"),
            BlockContent(template="subtitle", content="Subtitle from JSON"),
        ])
        content_path = tmp_path / "content.json"
        with open(content_path, "w") as f:
            f.write(content.model_dump_json(indent=2))

        # Fill from files
        writer = PowerPointWriter()
        output_path = tmp_path / "filled_from_json.pptx"
        result_path = writer.fill_template_from_files(
            str(SIMPLE_TEMPLATE),
            str(content_path),
            exported["template_analysis"],
            str(output_path)
        )

        # Verify
        assert Path(result_path).exists()
        prs = Presentation(result_path)
        slide1_texts = [shape.text for shape in prs.slides[0].shapes if hasattr(shape, "text")]
        assert "From JSON" in slide1_texts

    def test_output_directory_created(self, tmp_path):
        """Test that output directory is created if it doesn't exist."""
        # Analyze template
        analyzer = PowerPointAnalyzer()
        analysis = analyzer.analyze_template(str(SIMPLE_TEMPLATE))

        # Create content
        content = SlideContent(items=[
            BlockContent(template="title", content="Test")
        ])

        # Use nested directory that doesn't exist
        writer = PowerPointWriter()
        output_path = tmp_path / "nested" / "dirs" / "output.pptx"
        result_path = writer.fill_template(
            str(SIMPLE_TEMPLATE),
            content,
            analysis,
            str(output_path)
        )

        # Verify directory was created
        assert Path(result_path).exists()
        assert Path(result_path).parent.exists()

    def test_template_not_found(self):
        """Test handling of non-existent template."""
        writer = PowerPointWriter()
        content = SlideContent(items=[])
        analysis = PowerPointAnalyzer().analyze_template(str(SIMPLE_TEMPLATE))

        with pytest.raises(FileNotFoundError):
            writer.fill_template(
                "nonexistent.pptx",
                content,
                analysis,
                "output.pptx"
            )

    def test_end_to_end_workflow(self, tmp_path):
        """Test complete workflow: analyze -> fill -> verify."""
        # Step 1: Analyze template
        analyzer = PowerPointAnalyzer()
        analysis = analyzer.analyze_template(str(COMPLEX_TEMPLATE))

        # Verify we found the right fields
        assert len(analysis.fields) == 3

        # Step 2: Export analysis
        exported = analyzer.export_analysis(analysis, str(tmp_path))
        assert Path(exported["slide_fields"]).exists()
        assert Path(exported["template_analysis"]).exists()

        # Step 3: Create content (simulating content generation)
        content = SlideContent(items=[
            BlockContent(
                template="main_title",
                content="Q4 Results Presentation"
            ),
            BlockContent(
                template="date_info",
                content="December 31, 2024"
            ),
            BlockContent(
                template="author",
                content="Jane Smith"
            ),
        ])

        # Step 4: Fill template
        writer = PowerPointWriter()
        output_path = tmp_path / "final_output.pptx"
        result = writer.fill_template(
            str(COMPLEX_TEMPLATE),
            content,
            analysis,
            str(output_path)
        )

        # Step 5: Verify output
        assert Path(result).exists()
        prs = Presentation(result)

        # Check content was inserted
        slide_texts = [
            shape.text
            for shape in prs.slides[0].shapes
            if hasattr(shape, "text")
        ]
        assert "Q4 Results Presentation" in slide_texts
        assert "December 31, 2024" in slide_texts
        assert "Jane Smith" in slide_texts

        # Verify no template tags remain
        assert not any("<template:" in text for text in slide_texts)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
