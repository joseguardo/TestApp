"""Integration tests for PowerPoint analyzer."""
import json
import pytest
from pathlib import Path
from tools.powerpoint.analyzer import PowerPointAnalyzer
from tools.powerpoint.models import Block, SlideFields, TemplateAnalysis


# Get the fixtures directory
FIXTURES_DIR = Path(__file__).parent / "fixtures"
SIMPLE_TEMPLATE = FIXTURES_DIR / "simple_template.pptx"
COMPLEX_TEMPLATE = FIXTURES_DIR / "complex_template.pptx"


class TestPowerPointAnalyzer:
    """Test suite for PowerPointAnalyzer."""

    def test_analyzer_initialization(self):
        """Test that analyzer initializes correctly."""
        analyzer = PowerPointAnalyzer()
        assert analyzer is not None
        assert analyzer.style_extractor is not None

    def test_analyze_simple_template(self):
        """Test analyzing a simple template with basic fields."""
        analyzer = PowerPointAnalyzer()
        analysis = analyzer.analyze_template(str(SIMPLE_TEMPLATE))

        # Check basic structure
        assert isinstance(analysis, TemplateAnalysis)
        assert analysis.template_path == str(SIMPLE_TEMPLATE.absolute())
        assert len(analysis.fields) > 0

        # Should find 4 fields in simple template
        assert len(analysis.fields) == 4

        # Check field names
        field_names = [f.template for f in analysis.fields]
        assert "title" in field_names
        assert "subtitle" in field_names
        assert "section_title" in field_names
        assert "body_text" in field_names

        # Check that descriptions and examples are extracted
        title_field = next(f for f in analysis.fields if f.template == "title")
        assert title_field.description is not None
        assert "Main title" in title_field.description
        assert title_field.example is not None
        assert "Annual Report" in title_field.example

        # Check that section_title has no description (not provided)
        section_field = next(f for f in analysis.fields if f.template == "section_title")
        assert section_field.description is None
        assert section_field.example is None

    def test_analyze_complex_template(self):
        """Test analyzing a complex template with multiple styles."""
        analyzer = PowerPointAnalyzer()
        analysis = analyzer.analyze_template(str(COMPLEX_TEMPLATE))

        # Should find 3 automatable fields (header is fixed, no template tag)
        assert len(analysis.fields) == 3

        # Check field names
        field_names = [f.template for f in analysis.fields]
        assert "main_title" in field_names
        assert "date_info" in field_names
        assert "author" in field_names

        # Verify styles are different for each field
        main_title = next(f for f in analysis.fields if f.template == "main_title")
        date_info = next(f for f in analysis.fields if f.template == "date_info")
        author = next(f for f in analysis.fields if f.template == "author")

        # Main title should be Arial, bold, large, red
        assert main_title.style.font_name == "Arial"
        assert main_title.style.bold is True
        assert main_title.style.font_size == 40
        assert main_title.style.color_rgb == (192, 0, 0)

        # Date info should be Calibri, italic, blue
        assert date_info.style.font_name == "Calibri"
        assert date_info.style.italic is True
        assert date_info.style.font_size == 20
        assert date_info.style.color_rgb == (0, 112, 192)

        # Author should be Times New Roman, underlined, green
        assert author.style.font_name == "Times New Roman"
        assert author.style.underline is True
        assert author.style.font_size == 16
        assert author.style.color_rgb == (0, 128, 0)

    def test_slide_fields_generation(self):
        """Test that clean SlideFields are generated correctly."""
        analyzer = PowerPointAnalyzer()
        analysis = analyzer.analyze_template(str(SIMPLE_TEMPLATE))

        slide_fields = analysis.slide_fields

        # Check structure
        assert isinstance(slide_fields, SlideFields)
        assert len(slide_fields.items) == 4

        # Verify Block structure
        for block in slide_fields.items:
            assert isinstance(block, Block)
            assert block.template is not None
            assert isinstance(block.template, str)

        # Verify specific blocks
        title_block = next(b for b in slide_fields.items if b.template == "title")
        assert title_block.description is not None
        assert title_block.example is not None

    def test_export_analysis(self, tmp_path):
        """Test exporting analysis to JSON files."""
        analyzer = PowerPointAnalyzer()
        analysis = analyzer.analyze_template(str(SIMPLE_TEMPLATE))

        # Export to temporary directory
        output_files = analyzer.export_analysis(analysis, str(tmp_path))

        # Check that files were created
        assert "slide_fields" in output_files
        assert "template_analysis" in output_files

        slide_fields_path = Path(output_files["slide_fields"])
        analysis_path = Path(output_files["template_analysis"])

        assert slide_fields_path.exists()
        assert analysis_path.exists()

        # Verify slide_fields.json content
        with open(slide_fields_path, "r") as f:
            fields_data = json.load(f)
            assert "items" in fields_data
            assert len(fields_data["items"]) == 4

        # Verify template_analysis.json content
        with open(analysis_path, "r") as f:
            analysis_data = json.load(f)
            assert "template_path" in analysis_data
            assert "fields" in analysis_data
            assert "slide_fields" in analysis_data

        # Verify we can reload the analysis
        reloaded_analysis = TemplateAnalysis.model_validate(analysis_data)
        assert len(reloaded_analysis.fields) == 4

    def test_get_field_by_template_name(self):
        """Test retrieving fields by template name."""
        analyzer = PowerPointAnalyzer()
        analysis = analyzer.analyze_template(str(SIMPLE_TEMPLATE))

        # Get existing field
        title_field = analysis.get_field_by_template_name("title")
        assert title_field is not None
        assert title_field.template == "title"

        # Get non-existent field
        missing_field = analysis.get_field_by_template_name("nonexistent")
        assert missing_field is None

    def test_get_fields_for_slide(self):
        """Test retrieving fields for a specific slide."""
        analyzer = PowerPointAnalyzer()
        analysis = analyzer.analyze_template(str(SIMPLE_TEMPLATE))

        # Get fields from slide 0 (should have title and subtitle)
        slide0_fields = analysis.get_fields_for_slide(0)
        assert len(slide0_fields) == 2
        field_names = [f.template for f in slide0_fields]
        assert "title" in field_names
        assert "subtitle" in field_names

        # Get fields from slide 1 (should have section_title and body_text)
        slide1_fields = analysis.get_fields_for_slide(1)
        assert len(slide1_fields) == 2
        field_names = [f.template for f in slide1_fields]
        assert "section_title" in field_names
        assert "body_text" in field_names

    def test_template_pattern_parsing(self):
        """Test the template pattern regex."""
        analyzer = PowerPointAnalyzer()

        # Test full format
        text1 = "<template: field_name, description: This is a description, example: This is an example>"
        parsed1 = analyzer._parse_template_tag(text1)
        assert parsed1 is not None
        assert parsed1["template"] == "field_name"
        assert parsed1["description"] == "This is a description"
        assert parsed1["example"] == "This is an example"

        # Test minimal format
        text2 = "<template: simple_field>"
        parsed2 = analyzer._parse_template_tag(text2)
        assert parsed2 is not None
        assert parsed2["template"] == "simple_field"
        assert parsed2["description"] is None
        assert parsed2["example"] is None

        # Test with only description
        text3 = "<template: field, description: Only description here>"
        parsed3 = analyzer._parse_template_tag(text3)
        assert parsed3 is not None
        assert parsed3["template"] == "field"
        assert parsed3["description"] == "Only description here"
        assert parsed3["example"] is None

        # Test no match
        text4 = "Regular text without template tag"
        parsed4 = analyzer._parse_template_tag(text4)
        assert parsed4 is None

    def test_file_not_found(self):
        """Test handling of non-existent file."""
        analyzer = PowerPointAnalyzer()

        with pytest.raises(FileNotFoundError):
            analyzer.analyze_template("nonexistent.pptx")

    def test_invalid_file_extension(self):
        """Test handling of non-PPTX file."""
        analyzer = PowerPointAnalyzer()

        with pytest.raises(ValueError, match="must be a .pptx file"):
            analyzer.analyze_template("document.pdf")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
