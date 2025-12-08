# PowerPoint Tools - Quick Start

Get started with PowerPoint automation in 5 minutes!

## Installation

```bash
pip install python-pptx pydantic python-dotenv
```

## Quick Example

### 1. Create a Template

Open PowerPoint and create a template. Mark automatable fields:

```
<template: title>
<template: body>
```

Save as `my_template.pptx`

### 2. Run the Script

```python
from tools.powerpoint import PowerPointAnalyzer, PowerPointWriter, SlideContent, BlockContent

# Analyze template
analyzer = PowerPointAnalyzer()
analysis = analyzer.analyze_template("my_template.pptx")

# Create content
content = SlideContent(items=[
    BlockContent(template="title", content="Hello World"),
    BlockContent(template="body", content="This is automated!")
])

# Fill template
writer = PowerPointWriter()
writer.fill_template("my_template.pptx", content, analysis, "output.pptx")

print("✓ Done! Open output.pptx")
```

### 3. Open output.pptx

Your presentation is filled with content and styled perfectly!

## Try the Example

```bash
# From the tools directory
PYTHONPATH=src python3 src/tools/powerpoint/example.py
```

This creates a complete example in `src/tools/powerpoint/example_output/`

## Next Steps

- Read [USAGE.md](USAGE.md) for complete documentation
- Check [example.py](example.py) for working code
- Run tests: `python3 -m pytest src/tools/powerpoint/tests/ -v`
- Review [IMPLEMENTATION_SUMMARY.md](IMPLEMENTATION_SUMMARY.md) for architecture details

## Template Tag Format

Basic:
```
<template: field_name>
```

With metadata:
```
<template: field_name, description: What this field contains, example: Sample text>
```

## Common Patterns

### Export for Content Generation

```python
analyzer.export_analysis(analysis, "./output")
# Creates:
#   - slide_fields.json (for your content generator)
#   - template_analysis.json (for the writer)
```

### Load from JSON

```python
writer.fill_template_from_files(
    template_path="template.pptx",
    content_json_path="content.json",
    analysis_json_path="template_analysis.json",
    output_path="output.pptx"
)
```

### Query Fields

```python
# Get specific field
field = analysis.get_field_by_template_name("title")
print(f"Font: {field.style.font_name}")

# Get all fields on slide 0
fields = analysis.get_fields_for_slide(0)
```

## What Gets Preserved?

✅ Font family (Arial, Calibri, etc.)
✅ Font size
✅ Bold, italic, underline
✅ Text color
✅ Alignment (left, center, right, justify)
✅ Line spacing

## Need Help?

Check the test files for more examples:
- `tests/test_analyzer.py` - Analysis examples
- `tests/test_writer.py` - Filling examples
- `tests/fixtures/` - Sample templates

Happy automating! 🚀
