# LlamaParse

A powerful document parsing service that handles complex documents with tables, images, charts, and diagrams.

## Overview

LlamaParse is a specialized parsing tool that **interprets and converts documents into structured data**, extracting text, tables, images, and charts while preserving layout and formatting. It uses AI models to understand document structure and produce clean, usable output in formats like Markdown, HTML, and JSON.

### What LlamaParse Handles

- **Tables**: Complex multi-page tables with accurate cell extraction
- **Images & Diagrams**: Visual content extraction and description
- **Charts**: Data visualization parsing and conversion
- **Equations**: LaTeX format output for mathematical expressions
- **Diagrams**: Automatic conversion to Mermaid format

### Supported Document Types

PDF, DOCX, DOC, PPTX, PPT, XLSX, XLS, CSV, TXT, HTML, XML, images (JPG, PNG, SVG, WEBP), audio (MP3, WAV), video (MP4, MPEG), and more.

> Full list: https://developers.llamaindex.ai/python/cloud/llamaparse/features/supported_document_types/

---

## Quick Start

### Installation

```bash
pip install llama-cloud-services
```

### Basic Usage

```python
from llama_cloud_services import LlamaParse

# Initialize parser
parser = LlamaParse(
    api_key="llx-...",  # or set LLAMA_CLOUD_API_KEY in env
    num_workers=4,      # parallel processing for multiple files
    verbose=True,
    language="en"       # auto-detect with LanguageDetector tool
)

# Single file - synchronous
result = parser.parse("./my_file.pdf")

# Multiple files - synchronous batch
results = parser.parse(["./file1.pdf", "./file2.pdf"])

# Single file - asynchronous
result = await parser.aparse("./my_file.pdf")

# Multiple files - asynchronous batch
results = await parser.aparse(["./file1.pdf", "./file2.pdf"])
```

> **Note**: Use the `LanguageDetector` tool to automatically set the correct language for optimal parsing accuracy.

### Working with Results

The `JobResult` object provides multiple output formats:

```python
# Get Markdown documents (split by page)
markdown_documents = result.get_markdown_documents(split_by_page=True)

# Get plain text documents
text_documents = result.get_text_documents(split_by_page=False)

# Get extracted images
image_documents = result.get_image_documents(
    include_screenshot_images=True,
    include_object_images=False,
    image_download_dir="./images"  # optional: download to disk
)

# Access raw page-level data
for page in result.pages:
    print(page.text)           # Extracted text
    print(page.md)             # Markdown output
    print(page.images)         # Page images
    print(page.layout)         # Layout information
    print(page.structuredData) # Structured data extraction
```

### Result Metadata

The result is a JSON object containing the parsed data and a `job_metadata` field with:

- **job_pages**: Number of pages or sheets in the document
- **job_auto_mode_triggered_pages**: Pages upgraded to premium mode via auto_mode
- **job_is_cache_hit**: Whether the job was a cache hit (cache hits are not billed)

---

## Parsing Modes

LlamaParse offers different parsing modes organized by complexity and use case. Choose the mode that best fits your document type and accuracy requirements.

### Mode Comparison

| Mode | Complexity | Speed | Accuracy | Best For |
|------|-----------|-------|----------|----------|
| **Without AI** | Lowest | Fastest | Basic | Simple text extraction |
| **With LLM** | Low | Fast | Good | Standard documents |
| **With Agent** | Medium | Moderate | High | Complex layouts, tables |
| **Layout Agent** | Medium-High | Moderate | Very High | Visual citations, newspapers |
| **Document LLM** | High | Slower | Very High | Multi-page coherence |
| **Document Agent** | Highest | Slowest | Maximum | Complex multi-page docs |

---

## Basic Parsing Modes

### 1. Parse Without AI

**Fastest mode** - Extracts only layered text without AI processing.

**Features:**
- OCR for scanned documents
- Image extraction
- No markdown formatting
- No structural analysis

**Use Cases:**
- Simple text extraction
- Pre-processing pipeline
- When speed is critical

```python
parser = LlamaParse(
    api_key="llx-...",
    parse_mode="parse_page_without_llm"
)
```

---

### 2. Parse with LLM (Default)

**Standard mode** - Best balance of speed and accuracy for everyday documents.

**Features:**
- OCR + image extraction
- Structural analysis (headings, paragraphs)
- Markdown output
- Table detection and formatting
- LLM reconstructs document layout

**Use Cases:**
- Business documents
- Reports and presentations
- Standard PDFs with mixed content

```python
parser = LlamaParse(
    api_key="llx-...",
    parse_mode="parse_page_with_llm"  # Default mode
)
```

---

## Advanced Page-Level Modes

### 3. Parse with Agent

**Premium mode** - Designed for complex documents with tables and images.

**Features:**
- OCR + image extraction
- Agentic reasoning loop for accuracy
- Equation extraction (LaTeX format)
- Diagram conversion (Mermaid format)
- Maximum accuracy for complex layouts

**Use Cases:**
- Financial reports
- Scanned forms
- Technical documents with equations
- Visually dense layouts

```python
parser = LlamaParse(
    api_key="llx-...",
    parse_mode="parse_page_with_agent"
)
```

> **Important**: Ideal for extracting formulas used in financial calculations (interest rates, valuations, etc.)

---

### 4. Parse with Layout Agent

**Layout-aware mode** - Preserves exact positioning and visual structure.

**Features:**
- Vision-Language Models (VLMs) for layout preservation
- LaTeX equation preservation
- Mermaid diagram conversion
- Precise visual citations
- Scales efficiently with page complexity

**Use Cases:**
- Newspapers and magazines
- Documents requiring exact positioning
- Academic papers with complex layouts
- Multi-column layouts

```python
parser = LlamaParse(
    api_key="llx-...",
    parse_mode="parse_page_with_layout_agent"
)
```

---

## Document-Level Modes

For documents where context and structure span multiple pages (e.g., long tables, multi-section reports).

### 5. Parse Document with LLM

**Document-aware LLM** - Processes entire document for better coherence.

**Features:**
- Processes entire document at once (not page-by-page)
- Consistent heading hierarchy across pages
- Better section continuity
- Improved handling of multi-page tables
- Document-aware structural analysis

**Use Cases:**
- Long-form reports
- Documents with continuous sections
- Multi-page tables
- Books and manuals

```python
parser = LlamaParse(
    api_key="llx-...",
    parse_mode="parse_document_with_llm"
)
```

---

### 6. Parse Document with Agent

**Most powerful mode** - Maximum accuracy for complex multi-page documents.

**Features:**
- Document-level structural coherence
- Agentic reasoning across entire document
- Handles tables, images, diagrams, equations
- LLM/VLM combination for layout reconstruction
- Maintains context across pages

**Use Cases:**
- Complex financial reports (multi-page)
- Research papers with continuous content
- Technical documentation with cross-page references
- Legal documents with complex structure

```python
parser = LlamaParse(
    api_key="llx-...",
    parse_mode="parse_document_with_agent"
)
```

---

## Quick Start Presets

Pre-configured parsers optimized for common use cases.

### Cost Effective Preset

**For:** High-volume batch processing where perfect accuracy isn't critical.

**Ideal For:**
- Large document batches
- Everyday documents
- Mixed content (images, tables, text)
- Cost-sensitive applications

```python
parser = LlamaParse(
    api_key="llx-...",
    parse_mode="parse_page_with_llm",
    high_res_ocr=True,
    adaptive_long_table=True,
    outlined_table_extraction=True,
    output_tables_as_HTML=True
)
```

---

### Agentic Preset

**For:** Most documents with diagrams and images at reasonable cost.

**Strengths:**
- Great quality on majority of documents
- Equations in LaTeX format
- Diagrams converted to Mermaid
- OCR + image extraction
- Structural element identification (tables, headings)

**Limitations:**
- May struggle with very complex layouts or charts

```python
parser = LlamaParse(
    api_key="llx-...",
    parse_mode="parse_page_with_agent",
    model="openai-gpt-4-1-mini",
    high_res_ocr=True,
    adaptive_long_table=True,
    outlined_table_extraction=True,
    output_tables_as_HTML=True
)
```

> **Important**: Useful for formulas used in financial calculations (interest rates, etc.)

---

### Agentic Plus Preset

**For:** Complex, highly formatted documents requiring maximum accuracy.

**Ideal For:**
- Scanned financial reports
- Research papers
- Documents with dense charts, tables, and diagrams
- When accuracy is paramount

```python
parser = LlamaParse(
    api_key="llx-...",
    parse_mode="parse_page_with_agent",
    model="anthropic-sonnet-4.0",
    high_res_ocr=True,
    adaptive_long_table=True,
    outlined_table_extraction=True,
    output_tables_as_HTML=True
)
```

---

## Document Classification

Automatically categorize documents to apply optimal parsing strategies based on document type.

### Overview

The Classification module identifies document types (invoices, receipts, contracts, resumes, etc.) and returns predictions with confidence scores and reasoning. This enables intelligent routing to specialized parsing workflows.

**Workflow:**
1. Define classification rules
2. Submit documents for classification
3. Receive predictions (type, confidence, reasoning)
4. Route to appropriate parsing strategy

### Setup

```python
import os
from dotenv import load_dotenv
from llama_cloud.client import AsyncLlamaCloud
from llama_cloud.types import ClassifierRule, ClassifyParsingConfiguration, ParserLanguages
from llama_cloud_services.beta.classifier.client import ClassifyClient

# Load environment variables
load_dotenv()

# Initialize the client
client = AsyncLlamaCloud(token=os.environ["LLAMA_CLOUD_API_KEY"])
project_id = "your-project-id"
classify = ClassifyClient(client, project_id=project_id)
```

---

### Define Classification Rules

Create rules that describe document types you want to identify:

```python
rules = [
    ClassifierRule(
        type="invoice",
        description="Documents that contain an invoice number, invoice date, "
                   "bill-to section, and line items with totals."
    ),
    ClassifierRule(
        type="receipt",
        description="Short purchase receipts, typically from POS systems, "
                   "with merchant, items and total, often a single page."
    ),
    ClassifierRule(
        type="contract",
        description="Legal contracts with terms and conditions, signatures, "
                   "effective dates, and parties involved."
    ),
]
```

**Rule Components:**
- **type**: Unique identifier for the document type
- **description**: Detailed characteristics that distinguish this type

---

### Example Rule Sets

#### Financial Documents

```python
financial_rules = [
    ClassifierRule(
        type="invoice",
        description="Documents that contain an invoice number, invoice date, "
                   "bill-to section, and line items with totals."
    ),
    ClassifierRule(
        type="receipt",
        description="Short purchase receipts, typically from POS systems, "
                   "with merchant, items and total, often a single page."
    ),
    ClassifierRule(
        type="bank_statement",
        description="Financial statements showing transactions, balances, "
                   "account numbers, and date ranges for a bank account."
    ),
]
```

#### HR Documents

```python
hr_rules = [
    ClassifierRule(
        type="resume",
        description="Documents containing work experience, education, skills, "
                   "and contact information of job candidates."
    ),
    ClassifierRule(
        type="job_description",
        description="Documents describing job requirements, responsibilities, "
                   "qualifications, and company information."
    ),
    ClassifierRule(
        type="offer_letter",
        description="Formal employment offers with position, compensation, "
                   "start date, and benefits information."
    ),
]
```

---

### Configure Parsing Options

```python
parsing = ClassifyParsingConfiguration(
    lang=ParserLanguages.EN,  # EN, ES, FR, DE, etc.
    max_pages=5,              # Optional: parse first N pages only
    # target_pages=[1, 2, 3] # Optional: parse specific pages (1-indexed)
                              # Note: cannot be used with max_pages
)
```

**Available Languages:**
- `ParserLanguages.EN` - English
- `ParserLanguages.ES` - Spanish
- `ParserLanguages.FR` - French
- `ParserLanguages.DE` - German
- And more...

**Configuration Parameters:**
- **lang**: Document language for optimal OCR/parsing
- **max_pages**: Limit parsing to first N pages (useful for large docs)
- **target_pages**: Parse only specific pages (cannot combine with max_pages)

> **Note**: Use `LanguageDetector` to automatically determine the correct language.

---

### Classify Documents

#### Synchronous Classification

```python
results = classify.classify_file_paths(
    rules=rules,
    file_input_paths=[
        "/path/to/document1.pdf",
        "/path/to/document2.pdf",
        "/path/to/document3.pdf"
    ],
    parsing_configuration=parsing,
)
```

#### Asynchronous Classification

```python
results = await classify.aclassify_file_paths(
    rules=rules,
    file_input_paths=[
        "/path/to/document1.pdf",
        "/path/to/document2.pdf"
    ],
    parsing_configuration=parsing,
)
```

---

### Process Results

```python
for item in results.items:
    # Handle partial failures
    if item.result is None:
        print(f"Classification failed for file {item.file_id}")
        print(f"Job ID: {item.classify_job_id}")
        continue

    # Access classification results
    print(f"File: {item.file_id}")
    print(f"Type: {item.result.type}")
    print(f"Confidence: {item.result.confidence:.2%}")
    print(f"Reasoning: {item.result.reasoning}")
    print()
```

**Result Fields:**
- **type**: Classified document type
- **confidence**: Prediction confidence (0.0 - 1.0)
- **reasoning**: Explanation for the classification
- **file_id**: Original file identifier
- **classify_job_id**: Job ID for tracking

---

### Route to Parsing Strategies

Apply different parsing strategies based on document type:

```python
for item in results.items:
    if item.result is None:
        continue

    doc_type = item.result.type
    file_path = item.file_id

    # Route based on document type
    if doc_type == "invoice":
        # Structured parsing with table extraction
        parser = LlamaParse(
            parse_mode="parse_page_with_agent",
            output_tables_as_HTML=True
        )
        parsed_data = parser.parse(file_path)

    elif doc_type == "receipt":
        # Fast text extraction
        parser = LlamaParse(
            parse_mode="parse_page_with_llm",
            high_res_ocr=True
        )
        parsed_data = parser.parse(file_path)

    elif doc_type == "contract":
        # Document-level parsing for multi-page coherence
        parser = LlamaParse(
            parse_mode="parse_document_with_llm"
        )
        parsed_data = parser.parse(file_path)

    else:
        # Default parsing strategy
        parser = LlamaParse(parse_mode="parse_page_with_llm")
        parsed_data = parser.parse(file_path)
```

---

### Error Handling

```python
try:
    results = classify.classify_file_paths(
        rules=rules,
        file_input_paths=file_paths,
        parsing_configuration=parsing,
    )

    successful = []
    failed = []

    for item in results.items:
        if item.result is None:
            failed.append({
                'file_id': item.file_id,
                'job_id': item.classify_job_id
            })
        else:
            successful.append({
                'file_id': item.file_id,
                'type': item.result.type,
                'confidence': item.result.confidence
            })

    print(f"Successfully classified: {len(successful)}/{len(results.items)}")
    if failed:
        print(f"Failed classifications: {len(failed)}")
        for fail in failed:
            print(f"  - File: {fail['file_id']}, Job: {fail['job_id']}")

except Exception as e:
    print(f"Error during classification: {e}")
```

---

### Best Practices

1. **Write Clear Descriptions**
   - Make rule descriptions specific and distinctive
   - Include key features that differentiate document types
   - Avoid overlapping characteristics between types

2. **Test with Representative Samples**
   - Use diverse examples of each document type
   - Include edge cases and variations
   - Validate with real-world documents

3. **Monitor Confidence Scores**
   - Low confidence may indicate ambiguous documents
   - Review and refine rules when confidence is consistently low
   - Set confidence thresholds for automated routing

4. **Handle Errors Gracefully**
   - Always check for `None` results in production
   - Log failures for analysis
   - Implement fallback strategies

5. **Iterate on Rules**
   - Refine descriptions based on classification results
   - Add new rules as document types evolve
   - Remove or merge rules that cause confusion

---

### API Reference

#### ClassifierRule

Defines a document type and its characteristics.

**Attributes:**
- `type` (str): Unique identifier for the document type
- `description` (str): Detailed description of document characteristics

#### ClassifyParsingConfiguration

Controls how documents are parsed during classification.

**Attributes:**
- `lang` (ParserLanguages): Document language
- `max_pages` (int, optional): Maximum pages to parse
- `target_pages` (List[int], optional): Specific pages to parse (1-indexed)

#### ClassifyClient

Main interface for document classification.

**Methods:**
- `classify_file_paths()`: Synchronous classification
- `aclassify_file_paths()`: Asynchronous classification

**Parameters:**
- `rules` (List[ClassifierRule]): Classification rules
- `file_input_paths` (List[str]): Paths to documents
- `parsing_configuration` (ClassifyParsingConfiguration): Parsing settings

---

## Workflow

1. **Connect Documents**
   - Upload via API, SDK, or UI
   - Stream documents directly
   - Sync with enterprise data sources

2. **Configure Parsing**
   - Choose a preset for quick start
   - Or customize: model, output format, parsing instructions
   - Use classification to route documents intelligently

3. **Get Structured Results**
   - Receive parsed data ready for your application
   - Multiple output formats available
   - Preserve original document structure

---

## Integration with LanguageDetector

Automatically detect document language for optimal parsing:

```python
from llama_cloud_services import LlamaParse
from tools.languageDetection import LanguageDetector

# Detect language
detector = LanguageDetector()
language = detector.detect("./document.pdf")

# Use detected language in parsing
parser = LlamaParse(
    api_key="llx-...",
    language=language,
    parse_mode="parse_page_with_agent"
)

result = parser.parse("./document.pdf")

# Or use with classification
from llama_cloud.types import ParserLanguages

# Map detected language to ParserLanguages enum
language_map = {
    'en': ParserLanguages.EN,
    'es': ParserLanguages.ES,
    'fr': ParserLanguages.FR,
    'de': ParserLanguages.DE,
}

parsing_config = ClassifyParsingConfiguration(
    lang=language_map.get(language, ParserLanguages.EN)
)
```

---

## Additional Resources

- **API Documentation**: https://developers.llamaindex.ai/python/cloud/llamaparse/
- **API Key**: Contact your administrator or visit the LlamaIndex dashboard
- **Supported Types**: https://developers.llamaindex.ai/python/cloud/llamaparse/features/supported_document_types/
