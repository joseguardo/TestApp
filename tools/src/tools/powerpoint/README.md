# PowerPoint Tools - Usage Guide

This guide shows you how to use the PowerPoint tools to automate presentation generation from templates.

## Overview

The PowerPoint tools consist of three main components:

1. **PowerPointAnalyzer** - Analyzes templates and extracts automatable fields
2. **PowerPointWriter** - Fills templates with content while preserving styles
3. **PowerPointStyleExtractor** - Helper tool for style extraction and application

## Workflow

The typical workflow is:

```
Template PPTX → Analyzer → SlideFields JSON → Content Generator → Writer → Filled PPTX
```

1. User creates a template with `<template>` tags
2. Analyzer extracts field definitions and styles
3. Content generation tool (external) fills in the data
4. Writer creates the final presentation

## Installation

```bash
pip install python-pptx pydantic
```

## Step 1: Create a Template

In PowerPoint, create your template and mark automatable fields using this format:

```
<template: field_name>
```

Or with optional description and example:

```
<template: field_name, description: What this field contains, example: Sample content>
```

### Example Template Content

**Slide 1 - Title Slide:**
- Title box: `<template: presentation_title, description: Main title, example: Annual Report 2024>`
- Subtitle box: `<template: subtitle, description: Subtitle or date, example: Q4 Results>`

**Slide 2 - Content:**
- Title box: `<template: section_title>`
- Body box: `<template: section_body, description: Main content, example: Our revenue grew 25% this quarter>`

### Style Preservation

Each field will preserve its original formatting:
- Font family (Arial, Calibri, etc.)
- Font size
- Bold, italic, underline
- Text color
- Alignment (left, center, right, justify)
- Line spacing

## Step 2: Analyze the Template

```python
from tools.powerpoint import PowerPointAnalyzer

# Initialize analyzer
analyzer = PowerPointAnalyzer()

# Analyze the template
analysis = analyzer.analyze_template("template.pptx")

# Export for content generation
output_files = analyzer.export_analysis(analysis, "./output")

print(f"Found {len(analysis.fields)} automatable fields")
print(f"Exported to: {output_files['slide_fields']}")
```

This creates two JSON files:

### `slide_fields.json` - For Content Generation

Clean field definitions without style information:

```json
{
  "items": [
    {
      "template": "presentation_title",
      "description": "Main title",
      "example": "Annual Report 2024"
    },
    {
      "template": "subtitle",
      "description": "Subtitle or date",
      "example": "Q4 Results"
    }
  ]
}
```

### `template_analysis.json` - For Writer

Complete analysis including styles and metadata (internal use).

## Step 3: Generate Content

Your content generation tool (LLM, database, API, etc.) should create a JSON file matching this structure:

```python
from tools.powerpoint import SlideContent, BlockContent

content = SlideContent(items=[
    BlockContent(
        template="presentation_title",
        content="Annual Financial Report 2024"
    ),
    BlockContent(
        template="subtitle",
        content="Year-End Results and Outlook"
    ),
    BlockContent(
        template="section_title",
        content="Executive Summary"
    ),
    BlockContent(
        template="section_body",
        content="This year marked significant growth with revenue increasing by 25%..."
    )
])

# Save to JSON
with open("content.json", "w") as f:
    f.write(content.model_dump_json(indent=2))
```

## Step 4: Fill the Template

```python
from tools.powerpoint import PowerPointWriter
from tools.powerpoint.models import TemplateAnalysis, SlideContent
import json

# Load analysis
with open("template_analysis.json") as f:
    analysis = TemplateAnalysis.model_validate_json(f.read())

# Load content
with open("content.json") as f:
    content = SlideContent.model_validate_json(f.read())

# Fill template
writer = PowerPointWriter()
output = writer.fill_template(
    template_path="template.pptx",
    content=content,
    analysis=analysis,
    output_path="filled_presentation.pptx"
)

print(f"Created: {output}")
```

### Or use the convenience method:

```python
from tools.powerpoint import PowerPointWriter

writer = PowerPointWriter()
output = writer.fill_template_from_files(
    template_path="template.pptx",
    content_json_path="content.json",
    analysis_json_path="template_analysis.json",
    output_path="filled_presentation.pptx"
)
```

## Complete Example

```python
from tools.powerpoint import (
    PowerPointAnalyzer,
    PowerPointWriter,
    SlideContent,
    BlockContent
)

# Step 1: Analyze template
analyzer = PowerPointAnalyzer()
analysis = analyzer.analyze_template("my_template.pptx")

# Export for review
files = analyzer.export_analysis(analysis, "./analysis_output")
print(f"Fields exported to: {files['slide_fields']}")

# Step 2: Create content (in real use case, this comes from your content generator)
content = SlideContent(items=[
    BlockContent(
        template="title",
        content="My Presentation Title"
    ),
    BlockContent(
        template="body_text",
        content="This is the main content of my presentation."
    )
])

# Step 3: Fill template
writer = PowerPointWriter()
output = writer.fill_template(
    template_path="my_template.pptx",
    content=content,
    analysis=analysis,
    output_path="final_presentation.pptx"
)

print(f"✓ Generated presentation: {output}")
```

## Advanced Usage

### Query Fields by Slide

```python
# Get all fields from slide 0
slide0_fields = analysis.get_fields_for_slide(0)
print(f"Slide 0 has {len(slide0_fields)} automatable fields")
```

### Get Field Details

```python
# Get a specific field
title_field = analysis.get_field_by_template_name("presentation_title")
print(f"Font: {title_field.style.font_name}")
print(f"Size: {title_field.style.font_size}pt")
print(f"Bold: {title_field.style.bold}")
print(f"Color: {title_field.style.color_rgb}")
```

### Partial Filling

You don't need to provide content for all fields. Fields without content keep their template tags:

```python
# Only fill some fields
partial_content = SlideContent(items=[
    BlockContent(template="title", content="Only the title")
])

# Other fields will still show <template: ...>
writer.fill_template("template.pptx", partial_content, analysis, "partial.pptx")
```

### Working with Grouped Shapes

The analyzer automatically processes shapes inside groups. No special handling needed!

### Style Extraction

If you need to work with styles directly:

```python
from tools.powerpoint import PowerPointStyleExtractor
from pptx import Presentation

extractor = PowerPointStyleExtractor()
prs = Presentation("template.pptx")
shape = prs.slides[0].shapes[0]

# Extract style
style = extractor.extract_text_style(shape)
print(f"Font: {style.font_name}, Size: {style.font_size}")

# Apply style to another shape
extractor.apply_text_style(shape, "New content", style)
```

## Best Practices

1. **Naming Conventions**: Use descriptive field names like `executive_summary` instead of `text1`

2. **Use Descriptions**: Add descriptions and examples to help content generators understand context:
   ```
   <template: financial_metrics, description: Key financial KPIs, example: Revenue: $10M, Profit: $2M>
   ```

3. **Test Templates**: Always test with the analyzer first to ensure all tags are detected

4. **Style Consistency**: Keep similar content types in similar styles within your template

5. **Fixed Content**: Elements without `<template>` tags remain unchanged - perfect for headers, footers, logos

6. **Version Control**: Keep both the template PPTX and the analysis JSON in version control

## Troubleshooting

### Field Not Detected

- Check template tag format: `<template: name>` (space after colon)
- Ensure shape has text_frame property (most shapes do)
- Verify no special characters breaking the regex

### Style Not Applied

- Some shapes don't support all style properties
- Tables and complex shapes may need special handling
- Check that the shape type supports text_frame

### Wrong Content in Wrong Place

- Verify template field names match exactly in content
- Check for typos in field names
- Use `analysis.get_field_by_template_name()` to verify

## Running Tests

```bash
# Run all tests
python -m pytest src/tools/powerpoint/tests/ -v

# Run specific test file
python -m pytest src/tools/powerpoint/tests/test_analyzer.py -v

# Run with coverage
python -m pytest src/tools/powerpoint/tests/ --cov=tools.powerpoint
```

## API Reference

See individual tool docstrings for detailed API documentation:

- [analyzer.py](analyzer.py) - PowerPointAnalyzer
- [writer.py](writer.py) - PowerPointWriter
- [style_extractor.py](style_extractor.py) - PowerPointStyleExtractor
- [models.py](models.py) - Data models

## Support

For issues or questions, check:
- Test files for working examples
- Fixture templates in `tests/fixtures/`
- Original README.md for design goals
