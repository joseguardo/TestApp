"""
Example script demonstrating the complete PowerPoint automation workflow.

This script shows how to:
1. Analyze a template
2. Create content
3. Fill the template
"""

from pathlib import Path
from tools.powerpoint import (
    PowerPointAnalyzer,
    PowerPointWriter,
    SlideContent,
    BlockContent,
)


def main():
    """Run the complete workflow example."""

    print("=" * 60)
    print("PowerPoint Template Automation - Example Workflow")
    print("=" * 60)

    # Setup paths
    fixtures_dir = Path(__file__).parent / "tests" / "fixtures"
    template_path = fixtures_dir / "simple_template.pptx"
    output_dir = Path(__file__).parent / "example_output"
    output_dir.mkdir(exist_ok=True)

    # Step 1: Analyze the template
    print("\n[Step 1] Analyzing template...")
    analyzer = PowerPointAnalyzer()
    analysis = analyzer.analyze_template(str(template_path))

    print(f"✓ Found {len(analysis.fields)} automatable fields:")
    for field in analysis.fields:
        print(f"  - {field.template}")
        if field.description:
            print(f"    Description: {field.description}")
        print(f"    Style: {field.style.font_name} {field.style.font_size}pt")

    # Step 2: Export analysis
    print("\n[Step 2] Exporting analysis...")
    exported = analyzer.export_analysis(analysis, str(output_dir))
    print(f"✓ Exported slide_fields.json: {exported['slide_fields']}")
    print(f"✓ Exported template_analysis.json: {exported['template_analysis']}")

    # Step 3: Create content
    print("\n[Step 3] Creating content...")
    content = SlideContent(
        items=[
            BlockContent(
                template="title",
                content="Automated Presentation Generation Demo",
            ),
            BlockContent(
                template="subtitle",
                content="Created with PowerPoint Tools - 2024",
            ),
            BlockContent(
                template="section_title",
                content="Introduction to Automation",
            ),
            BlockContent(
                template="body_text",
                content=(
                    "This presentation was automatically generated using the PowerPoint "
                    "automation tools. The content was inserted while preserving all "
                    "original formatting from the template, including fonts, colors, "
                    "sizes, and alignment."
                ),
            ),
        ]
    )

    # Save content to JSON
    content_path = output_dir / "example_content.json"
    with open(content_path, "w", encoding="utf-8") as f:
        f.write(content.model_dump_json(indent=2))
    print(f"✓ Saved content to: {content_path}")

    # Step 4: Fill the template
    print("\n[Step 4] Filling template...")
    writer = PowerPointWriter()
    output_pptx = output_dir / "filled_presentation.pptx"

    result = writer.fill_template(
        template_path=str(template_path),
        content=content,
        analysis=analysis,
        output_path=str(output_pptx),
    )

    print(f"✓ Created presentation: {result}")

    # Step 5: Summary
    print("\n" + "=" * 60)
    print("Workflow Complete!")
    print("=" * 60)
    print(f"\nGenerated files in: {output_dir}")
    print(f"  - slide_fields.json       (for content generation)")
    print(f"  - template_analysis.json  (for writer)")
    print(f"  - example_content.json    (sample content)")
    print(f"  - filled_presentation.pptx (final output)")
    print("\nYou can now:")
    print("  1. Open the filled presentation to see the results")
    print("  2. Review the JSON files to understand the data structure")
    print("  3. Integrate this into your content generation pipeline")


def example_query_analysis():
    """Example of querying analysis results."""
    print("\n" + "=" * 60)
    print("Example: Querying Analysis Results")
    print("=" * 60)

    fixtures_dir = Path(__file__).parent / "tests" / "fixtures"
    template_path = fixtures_dir / "complex_template.pptx"

    analyzer = PowerPointAnalyzer()
    analysis = analyzer.analyze_template(str(template_path))

    # Query by field name
    print("\n[Query 1] Get specific field:")
    title_field = analysis.get_field_by_template_name("main_title")
    if title_field:
        print(f"  Field: {title_field.template}")
        print(f"  Shape: {title_field.shape_name}")
        print(f"  Slide: {title_field.slide_index}")
        print(f"  Style: {title_field.style.font_name}, "
              f"{title_field.style.font_size}pt, "
              f"Bold={title_field.style.bold}, "
              f"Color={title_field.style.color_rgb}")

    # Query by slide
    print("\n[Query 2] Get all fields from slide 0:")
    slide0_fields = analysis.get_fields_for_slide(0)
    for field in slide0_fields:
        print(f"  - {field.template}: {field.shape_name}")

    # Get all unique slides with automatable content
    print("\n[Query 3] Slides with automatable content:")
    unique_slides = set(f.slide_index for f in analysis.fields)
    print(f"  Slides: {sorted(unique_slides)}")


if __name__ == "__main__":
    # Run main workflow
    main()

    # Run query examples
    example_query_analysis()

    print("\n✓ All examples completed successfully!")
