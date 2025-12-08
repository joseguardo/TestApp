# DOCX Template Tool - Integration Guide

## Installation

```bash
pip install python-docx>=0.8.11
```

## Quick Start (3 Steps)

### 1. Create a Template
Create a Word document with template tags:
```
<template: company_name>
<template: executive_summary, description: Brief overview, example: This quarter...>
```

### 2. Analyze Template (One-Time Setup)
```python
from tools.docx import DocxAnalyzer

analyzer = DocxAnalyzer()
analysis = analyzer.analyze_template("template.docx")
# Save for reuse
analyzer.export_analysis(analysis, "./templates")
```

This creates:
- `document_fields.json` - Send to LLM/user for content generation
- `template_analysis.json` - Keep server-side for filling

### 3. Fill Template (Runtime)
```python
from tools.docx import DocxWriter, DocumentContent, BlockContent

# Your content (from form, LLM, database, etc.)
content = DocumentContent(items=[
    BlockContent(template="company_name", content="Acme Corp"),
    BlockContent(template="executive_summary", content="Strong Q4 results...")
])

# Fill template
writer = DocxWriter()
output_path = writer.fill_template(
    template_path="template.docx",
    content=content,
    analysis=analysis,  # Loaded from JSON
    output_path="output.docx"
)
```

## Web API Pattern

```python
from fastapi import FastAPI, UploadFile
from tools.docx import DocxWriter, DocumentContent, TemplateAnalysis
import json

app = FastAPI()

# Load analysis once at startup
with open("template_analysis.json") as f:
    ANALYSIS = TemplateAnalysis.model_validate_json(f.read())

@app.post("/generate-document")
async def generate(content: DocumentContent):
    writer = DocxWriter()
    output = writer.fill_template(
        "template.docx",
        content,
        ANALYSIS,
        f"output/{uuid4()}.docx"
    )
    return FileResponse(output)
```

## Database Integration

```python
# Map DB fields to template
content = DocumentContent(items=[
    BlockContent(template=field_name, content=row[column])
    for field_name, column in field_mapping.items()
])
```

## LLM Integration

```python
# 1. Get field definitions
fields_json = analysis.document_fields.model_dump_json()

# 2. Send to LLM
prompt = f"Generate content for: {fields_json}"
response = llm.generate(prompt)

# 3. Parse and fill
content = DocumentContent.model_validate_json(response)
writer.fill_template("template.docx", content, analysis, "output.docx")
```

## Key Points

- **Analyze once**: Cache `template_analysis.json` per template
- **Fill many times**: Reuse analysis for all document generations
- **Parallel safe**: Each `fill_template()` creates a new file
- **Style preservation**: Original formatting is maintained automatically
- **Partial filling**: Missing fields keep their `<template: ...>` tags

## File Structure
```
/templates/
  ├── contract_template.docx
  ├── contract_analysis.json
  ├── report_template.docx
  └── report_analysis.json
/output/
  └── generated_docs/
```

## API Reference

### DocxAnalyzer
- `analyze_template(template_path: str) -> TemplateAnalysis`
- `export_analysis(analysis: TemplateAnalysis, output_dir: str) -> Dict[str, str]`

### DocxWriter
- `fill_template(template_path: str, content: DocumentContent, analysis: TemplateAnalysis, output_path: str) -> str`
- `fill_template_from_files(template_path: str, content_json_path: str, analysis_json_path: str, output_path: str) -> str`

### DocxStyleExtractor
- `extract_text_style(paragraph) -> TextStyle`
- `apply_text_style(paragraph, content: str, style: TextStyle) -> None`
- `copy_style_between_paragraphs(source_paragraph, target_paragraph) -> None`

## Supported Locations

Template tags can be placed in:
- **Body paragraphs**
- **Table cells**
- **Headers** (per section)
- **Footers** (per section)

## Template Tag Format

```
<template: field_name>
<template: field_name, description: What goes here>
<template: field_name, description: What goes here, example: Sample text>
```

- `field_name` - Required, used as identifier
- `description` - Optional, helpful for content generators
- `example` - Optional, helpful for LLMs

All components are case-insensitive and flexible with whitespace.
