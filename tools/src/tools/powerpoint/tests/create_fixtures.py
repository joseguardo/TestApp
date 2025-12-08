"""Script to create test fixture PowerPoint files."""
from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor


def create_simple_template():
    """
    Create a simple template with basic text shapes.

    This template has:
    - Slide 1: Title and subtitle with template tags
    - Slide 2: Title and body text with template tags
    """
    prs = Presentation()
    prs.slide_width = Inches(10)
    prs.slide_height = Inches(7.5)

    # Slide 1: Title slide
    blank_layout = prs.slide_layouts[6]  # Blank layout
    slide1 = prs.slides.add_slide(blank_layout)

    # Add title textbox
    title_box = slide1.shapes.add_textbox(
        left=Inches(1),
        top=Inches(2),
        width=Inches(8),
        height=Inches(1)
    )
    title_frame = title_box.text_frame
    title_frame.text = "<template: title, description: Main title of the presentation, example: Annual Report 2024>"

    # Format title
    title_para = title_frame.paragraphs[0]
    title_para.alignment = PP_ALIGN.CENTER
    title_run = title_para.runs[0]
    title_run.font.name = "Arial"
    title_run.font.size = Pt(44)
    title_run.font.bold = True
    title_run.font.color.rgb = RGBColor(0, 51, 102)  # Dark blue

    # Add subtitle textbox
    subtitle_box = slide1.shapes.add_textbox(
        left=Inches(1),
        top=Inches(3.5),
        width=Inches(8),
        height=Inches(0.8)
    )
    subtitle_frame = subtitle_box.text_frame
    subtitle_frame.text = "<template: subtitle, description: Subtitle or date, example: Q4 Financial Results>"

    # Format subtitle
    subtitle_para = subtitle_frame.paragraphs[0]
    subtitle_para.alignment = PP_ALIGN.CENTER
    subtitle_run = subtitle_para.runs[0]
    subtitle_run.font.name = "Arial"
    subtitle_run.font.size = Pt(24)
    subtitle_run.font.italic = True
    subtitle_run.font.color.rgb = RGBColor(89, 89, 89)  # Gray

    # Slide 2: Content slide
    slide2 = prs.slides.add_slide(blank_layout)

    # Add title textbox
    title2_box = slide2.shapes.add_textbox(
        left=Inches(1),
        top=Inches(0.5),
        width=Inches(8),
        height=Inches(0.8)
    )
    title2_frame = title2_box.text_frame
    title2_frame.text = "<template: section_title>"

    # Format title
    title2_para = title2_frame.paragraphs[0]
    title2_para.alignment = PP_ALIGN.LEFT
    title2_run = title2_para.runs[0]
    title2_run.font.name = "Calibri"
    title2_run.font.size = Pt(32)
    title2_run.font.bold = True
    title2_run.font.color.rgb = RGBColor(0, 0, 0)

    # Add body textbox
    body_box = slide2.shapes.add_textbox(
        left=Inches(1),
        top=Inches(2),
        width=Inches(8),
        height=Inches(4)
    )
    body_frame = body_box.text_frame
    body_frame.text = "<template: body_text, description: Main content of the slide, example: This section covers our key findings and recommendations for the upcoming fiscal year.>"

    # Format body
    body_para = body_frame.paragraphs[0]
    body_para.alignment = PP_ALIGN.LEFT
    body_run = body_para.runs[0]
    body_run.font.name = "Calibri"
    body_run.font.size = Pt(18)
    body_run.font.color.rgb = RGBColor(0, 0, 0)

    return prs


def create_complex_template():
    """
    Create a complex template with multiple styles.

    This template demonstrates:
    - Multiple text boxes with different styles
    - Grouped shapes
    - Mixed automatable and fixed content
    """
    prs = Presentation()
    prs.slide_width = Inches(10)
    prs.slide_height = Inches(7.5)

    # Slide 1: Mixed content
    blank_layout = prs.slide_layouts[6]
    slide1 = prs.slides.add_slide(blank_layout)

    # Fixed header (no template tag)
    header_box = slide1.shapes.add_textbox(
        left=Inches(0.5),
        top=Inches(0.3),
        width=Inches(9),
        height=Inches(0.5)
    )
    header_frame = header_box.text_frame
    header_frame.text = "Company Confidential - Internal Use Only"
    header_para = header_frame.paragraphs[0]
    header_para.alignment = PP_ALIGN.RIGHT
    header_run = header_para.runs[0]
    header_run.font.name = "Arial"
    header_run.font.size = Pt(10)
    header_run.font.color.rgb = RGBColor(128, 128, 128)

    # Automatable title - Red bold
    title_box = slide1.shapes.add_textbox(
        left=Inches(1),
        top=Inches(1.5),
        width=Inches(8),
        height=Inches(1)
    )
    title_frame = title_box.text_frame
    title_frame.text = "<template: main_title, description: The main presentation title, example: Strategic Initiative Overview>"

    title_para = title_frame.paragraphs[0]
    title_para.alignment = PP_ALIGN.CENTER
    title_run = title_para.runs[0]
    title_run.font.name = "Arial"
    title_run.font.size = Pt(40)
    title_run.font.bold = True
    title_run.font.color.rgb = RGBColor(192, 0, 0)  # Red

    # Automatable subtitle - Blue italic
    subtitle_box = slide1.shapes.add_textbox(
        left=Inches(1),
        top=Inches(3),
        width=Inches(8),
        height=Inches(0.8)
    )
    subtitle_frame = subtitle_box.text_frame
    subtitle_frame.text = "<template: date_info, description: Date or event information, example: Annual Planning Session 2024>"

    subtitle_para = subtitle_frame.paragraphs[0]
    subtitle_para.alignment = PP_ALIGN.CENTER
    subtitle_run = subtitle_para.runs[0]
    subtitle_run.font.name = "Calibri"
    subtitle_run.font.size = Pt(20)
    subtitle_run.font.italic = True
    subtitle_run.font.color.rgb = RGBColor(0, 112, 192)  # Blue

    # Automatable author - Green underlined
    author_box = slide1.shapes.add_textbox(
        left=Inches(1),
        top=Inches(4),
        width=Inches(8),
        height=Inches(0.5)
    )
    author_frame = author_box.text_frame
    author_frame.text = "<template: author>"

    author_para = author_frame.paragraphs[0]
    author_para.alignment = PP_ALIGN.CENTER
    author_run = author_para.runs[0]
    author_run.font.name = "Times New Roman"
    author_run.font.size = Pt(16)
    author_run.font.underline = True
    author_run.font.color.rgb = RGBColor(0, 128, 0)  # Green

    return prs


def create_fixtures(output_dir: Path):
    """
    Create all test fixtures.

    Args:
        output_dir: Directory to save the fixture files
    """
    output_dir.mkdir(parents=True, exist_ok=True)

    # Create simple template
    simple_prs = create_simple_template()
    simple_path = output_dir / "simple_template.pptx"
    simple_prs.save(str(simple_path))
    print(f"Created: {simple_path}")

    # Create complex template
    complex_prs = create_complex_template()
    complex_path = output_dir / "complex_template.pptx"
    complex_prs.save(str(complex_path))
    print(f"Created: {complex_path}")


if __name__ == "__main__":
    # Create fixtures in the tests/fixtures directory
    fixtures_dir = Path(__file__).parent / "fixtures"
    create_fixtures(fixtures_dir)
    print("\nTest fixtures created successfully!")
