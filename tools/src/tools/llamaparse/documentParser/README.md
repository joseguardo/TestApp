# DocumentParser

A plug-and-play document parsing tool that extracts structured content from various file formats and returns clean markdown output.

## Overview

`DocumentParser` is a simple, robust tool for parsing documents using LlamaParse. It handles complex documents with tables, images, charts, and diagrams, converting them into markdown-formatted text ready for downstream processing.

**Key Features:**
- Single interface for all parsing modes
- Batch processing support
- Synchronous and asynchronous operations
- Markdown output for easy integration
- Built on the `Tool` base class architecture

---

## Installation

```bash
pip install llama-cloud-services
```

Set your API key as an environment variable:
```bash
export LLAMA_CLOUD_API_KEY="llx-..."
```

---

## Quick Start

### Basic Usage

```python
from tools.llamaparse.documentParser import DocumentParser

# Initialize parser
parser = DocumentParser()

# Parse single document
markdown = parser.parse("document.pdf")
print(markdown)

# Parse multiple documents
markdowns = parser.parse(["file1.pdf", "file2.pdf", "file3.pdf"])
for md in markdowns:
    print(md)
```

### Asynchronous Usage

```python
from tools.llamaparse.documentParser import DocumentParser

# Initialize parser
parser = DocumentParser()

# Parse single document asynchronously
markdown = await parser.aparse("document.pdf")

# Parse batch asynchronously
markdowns = await parser.aparse(["file1.pdf", "file2.pdf"])
```

---

## Configuration

### Initialization Parameters

```python
parser = DocumentParser(
    api_key="llx-...",      # Optional if LLAMA_CLOUD_API_KEY is set
    num_workers=4,          # Parallel workers for batch processing
    verbose=True,           # Enable detailed logging
    language="en"           # Document language (en, fr, es, de, etc.)
)
```

**Parameters:**
- **api_key** (str): LlamaParse API key. Falls back to `LLAMA_CLOUD_API_KEY` environment variable
- **num_workers** (int): Number of parallel workers for batch processing (default: 4)
- **verbose** (bool): Enable verbose logging (default: False)
- **language** (str): Document language for optimal OCR/parsing (default: "en")

> **Note**: Consider using the `LanguageDetector` tool to automatically detect document language before parsing.

---

## Parsing Modes

DocumentParser supports 6 parsing modes with different complexity and accuracy levels.

### Mode Comparison

| Mode | Complexity | Speed | Accuracy | Best For |
|------|-----------|-------|----------|----------|
| `parse_page_without_llm` | Lowest | Fastest | Basic | Simple text extraction |
| `parse_page_with_llm` | Low | Fast | Good | Standard documents (default) |
| `parse_page_with_agent` | Medium | Moderate | High | Complex layouts, tables |
| `parse_page_with_layout_agent` | Medium-High | Moderate | Very High | Visual citations, newspapers |
| `parse_document_with_llm` | High | Slower | Very High | Multi-page coherence |
| `parse_document_with_agent` | Highest | Slowest | Maximum | Complex multi-page docs |

---

## Parsing Mode Details

### 1. parse_page_without_llm

**Fastest mode** - Basic text extraction without AI processing.

```python
markdown = parser.parse(
    "document.pdf",
    parse_mode="parse_page_without_llm"
)
```

**Use Cases:**
- Simple text extraction
- Pre-processing pipelines
- When speed is critical

---

### 2. parse_page_with_llm (Default)

**Standard mode** - Balanced speed and accuracy for everyday documents.

```python
markdown = parser.parse(
    "document.pdf",
    parse_mode="parse_page_with_llm"  # Default
)

# Or simply
markdown = parser.parse("document.pdf")
```

**Use Cases:**
- Business documents
- Reports and presentations
- Standard PDFs with mixed content

---

### 3. parse_page_with_agent

**Premium mode** - Designed for complex documents with tables and images.

```python
markdown = parser.parse(
    "financial_report.pdf",
    parse_mode="parse_page_with_agent"
)
```

**Features:**
- Equation extraction (LaTeX format)
- Diagram conversion (Mermaid format)
- Maximum accuracy for complex layouts

**Use Cases:**
- Financial reports
- Scanned forms
- Technical documents with equations
- Visually dense layouts

---

### 4. parse_page_with_layout_agent

**Layout-aware mode** - Preserves exact positioning and visual structure.

```python
markdown = parser.parse(
    "newspaper.pdf",
    parse_mode="parse_page_with_layout_agent"
)
```

**Features:**
- Vision-Language Models for layout preservation
- LaTeX equation preservation
- Precise visual citations

**Use Cases:**
- Newspapers and magazines
- Documents requiring exact positioning
- Academic papers with complex layouts
- Multi-column layouts

---

### 5. parse_document_with_llm

**Document-aware mode** - Processes entire document for better coherence.

```python
markdown = parser.parse(
    "long_report.pdf",
    parse_mode="parse_document_with_llm"
)
```

**Features:**
- Processes entire document at once (not page-by-page)
- Consistent heading hierarchy across pages
- Better section continuity
- Improved multi-page table handling

**Use Cases:**
- Long-form reports
- Documents with continuous sections
- Multi-page tables
- Books and manuals

---

### 6. parse_document_with_agent

**Most powerful mode** - Maximum accuracy for complex multi-page documents.

```python
markdown = parser.parse(
    "complex_financial_report.pdf",
    parse_mode="parse_document_with_agent"
)
```

**Features:**
- Document-level structural coherence
- Agentic reasoning across entire document
- Handles tables, images, diagrams, equations
- Maintains context across pages

**Use Cases:**
- Complex financial reports (multi-page)
- Research papers with continuous content
- Technical documentation with cross-page references
- Legal documents with complex structure

---

## Advanced Configuration

You can pass additional LlamaParse configuration options:

```python
markdown = parser.parse(
    "document.pdf",
    parse_mode="parse_page_with_agent",
    high_res_ocr=True,                    # High resolution OCR
    adaptive_long_table=True,             # Adaptive long table detection
    outlined_table_extraction=True,       # Extract outlined tables
    output_tables_as_HTML=False,          # Tables as markdown (not HTML)
    model="anthropic-sonnet-4.0"          # Specific model for agent mode
)
```

**Common Options:**
- **high_res_ocr** (bool): Use high resolution OCR (slower but more precise)
- **adaptive_long_table** (bool): Detect and adapt output for long tables
- **outlined_table_extraction** (bool): Extract outlined tables
- **output_tables_as_HTML** (bool): Output tables as HTML in markdown
- **model** (str): Model to use for agent modes (e.g., "anthropic-sonnet-4.0", "openai-gpt-4-1-mini")

---

## Batch Processing

Process multiple documents in parallel:

```python
# Synchronous batch
markdowns = parser.parse([
    "document1.pdf",
    "document2.pdf",
    "document3.pdf"
], parse_mode="parse_page_with_llm")

for i, markdown in enumerate(markdowns):
    print(f"Document {i+1}:")
    print(markdown[:200])  # First 200 chars
    print("---")

# Asynchronous batch
markdowns = await parser.aparse([
    "file1.pdf",
    "file2.pdf"
], parse_mode="parse_page_with_agent")
```

**Note**: The `num_workers` parameter controls parallelization during batch processing.

---

## Integration Patterns

### With LanguageDetector

```python
from tools.languageDetection import LanguageDetector
from tools.llamaparse.documentParser import DocumentParser

# Detect language
detector = LanguageDetector()
language = detector.detect("document.pdf")

# Parse with detected language
parser = DocumentParser(language=language)
markdown = parser.parse("document.pdf")
```

### In a Processing Pipeline

```python
from tools.llamaparse.documentParser import DocumentParser

def process_document(file_path: str) -> dict:
    """Process document and extract metadata."""
    parser = DocumentParser()

    # Parse document
    markdown = parser.parse(
        file_path,
        parse_mode="parse_page_with_agent"
    )

    # Further processing
    word_count = len(markdown.split())

    return {
        'file': file_path,
        'markdown': markdown,
        'word_count': word_count
    }

# Use in workflow
result = process_document("report.pdf")
```

### With Document Classification

```python
from tools.llamaparse.documentParser import DocumentParser
from tools.llamaparse.documentClassifier import DocumentClassifier

# Classify document type
classifier = DocumentClassifier(rules=[...])
classification = classifier.classify("document.pdf")

# Route to appropriate parsing mode
parser = DocumentParser()

if classification['type'] == 'financial_report':
    markdown = parser.parse(
        "document.pdf",
        parse_mode="parse_page_with_agent"
    )
elif classification['type'] == 'simple_invoice':
    markdown = parser.parse(
        "document.pdf",
        parse_mode="parse_page_with_llm"
    )
```

---

## Error Handling

```python
from tools.llamaparse.documentParser import DocumentParser

parser = DocumentParser()

try:
    markdown = parser.parse(
        "document.pdf",
        parse_mode="parse_page_with_agent"
    )
    print(f"Successfully parsed: {len(markdown)} characters")

except ValueError as e:
    print(f"Invalid configuration: {e}")

except FileNotFoundError as e:
    print(f"File not found: {e}")

except ImportError as e:
    print(f"Missing dependency: {e}")

except Exception as e:
    print(f"Parsing error: {e}")
```

---

## Supported Document Types

PDF, DOCX, DOC, PPTX, PPT, XLSX, XLS, CSV, TXT, HTML, XML, images (JPG, PNG, SVG, WEBP), audio (MP3, WAV), video (MP4, MPEG), and more.

> Full list: https://developers.llamaindex.ai/python/cloud/llamaparse/features/supported_document_types/

---

## Architecture

`DocumentParser` follows the tools repository architecture:

- **Inherits from Tool**: Automatic environment variable loading
- **Lazy Loading**: LlamaParse is imported only when needed
- **Plug-and-Play**: Minimal configuration required
- **Extensible**: Easy to wrap in custom workflows

---

## Best Practices

1. **Choose the Right Mode**
   - Use `parse_page_with_llm` (default) for most documents
   - Use `parse_page_with_agent` for complex layouts with tables/equations
   - Use `parse_document_with_*` modes when context spans multiple pages

2. **Optimize Batch Processing**
   - Adjust `num_workers` based on your system resources
   - Use async methods for better concurrency

3. **Language Detection**
   - Use `LanguageDetector` to set the correct language
   - This improves OCR and parsing accuracy

4. **Handle Errors Gracefully**
   - Always wrap parsing in try-except blocks
   - Log failures for debugging

5. **Consider Costs**
   - Higher complexity modes are more expensive
   - Use appropriate mode for your accuracy requirements

---

## API Reference

### DocumentParser

Main class for document parsing.

#### Constructor

```python
DocumentParser(
    api_key: str = "",
    num_workers: int = 4,
    verbose: bool = False,
    language: str = "en"
)
```

#### Methods

**parse(file_path, parse_mode="parse_page_with_llm", **kwargs)**

Synchronously parse document(s).

- **Parameters:**
  - `file_path` (str | List[str]): Single file path or list of paths
  - `parse_mode` (str): One of 6 supported parsing modes
  - `**kwargs`: Additional LlamaParse options

- **Returns:** str | List[str] - Markdown content

**aparse(file_path, parse_mode="parse_page_with_llm", **kwargs)**

Asynchronously parse document(s).

- **Parameters:** Same as `parse()`
- **Returns:** str | List[str] - Markdown content

---

## Additional Resources

- **LlamaParse Documentation**: https://developers.llamaindex.ai/python/cloud/llamaparse/
- **API Key**: Contact your administrator or visit the LlamaIndex dashboard
- **Base Tool Class**: See `tools/docs/CLAUDE.md` for architecture details
