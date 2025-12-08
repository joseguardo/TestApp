
# Language Detector

A minimalistic and robust tool for detecting the language of document files.

## Overview

The `LanguageDetector` class detects the language of various document formats and returns simple ISO 639-1 language codes (e.g., 'en', 'fr', 'es', 'de').

## Supported Formats

- **PDF** (.pdf)
- **Word Documents** (.docx)
- **Excel Spreadsheets** (.xlsx)
- **PowerPoint Presentations** (.pptx)

## Installation

The detector requires several dependencies depending on the file formats you need to process:

### Core Dependency (Required)
```bash
pip install langdetect
```

### Format-Specific Dependencies

Install all required dependencies:
```bash
pip install PyPDF2 python-docx openpyxl python-pptx
```

## Usage

### Basic Example

```python
from tools.languageDetection import LanguageDetector

# Initialize the detector
detector = LanguageDetector()

# Detect language from a file
language = detector.detect("document.pdf")
print(language)  # Output: 'en'
```

### Supported Language Codes

The detector returns ISO 639-1 language codes:
- `'en'` - English
- `'fr'` - French
- `'es'` - Spanish
- `'de'` - German
- `'it'` - Italian
- `'pt'` - Portuguese
- `'ru'` - Russian
- `'zh-cn'` - Chinese (Simplified)
- `'ja'` - Japanese
- And many more...

### Error Handling

The detector provides clear error messages:

```python
from tools.languageDetection import LanguageDetector

detector = LanguageDetector()

try:
    language = detector.detect("file.pdf")
    print(f"Detected language: {language}")
except FileNotFoundError as e:
    print(f"File not found: {e}")
except ValueError as e:
    print(f"Detection error: {e}")
except ImportError as e:
    print(f"Missing dependency: {e}")
```

## Integration with LlamaParse

This tool is designed to work seamlessly with LlamaParse:

```python
from llama_cloud_services import LlamaParse
from tools.languageDetection import LanguageDetector

# Detect the language
detector = LanguageDetector()
language = detector.detect("./my_file.pdf")

# Use detected language in LlamaParse
parser = LlamaParse(
    api_key="llx-...",
    num_workers=4,
    verbose=True,
    language=language  # Automatically set the correct language
)

result = parser.parse("./my_file.pdf")
```

## Architecture

The `LanguageDetector` class inherits from the `Tool` base class, following the tools repository architecture:

- **Inheritance**: Extends `Tool` base class
- **Environment Variables**: Automatically loads `.env` files
- **Lazy Loading**: Dependencies are loaded only when needed
- **Extensible**: Easy to add support for additional file formats

## Implementation Details

### Text Extraction

Each file format has a dedicated extraction method:
- `_extract_text_from_pdf()` - Uses PyPDF2
- `_extract_text_from_docx()` - Uses python-docx
- `_extract_text_from_xlsx()` - Uses openpyxl
- `_extract_text_from_pptx()` - Uses python-pptx

### Language Detection

The tool uses the `langdetect` library, which:
- Is based on Google's language-detection library
- Supports 55+ languages
- Returns ISO 639-1 codes
- Handles multi-language documents by detecting the dominant language

## Limitations

1. **Minimum Text**: Requires sufficient text content for accurate detection
2. **Mixed Languages**: Returns the dominant language in multi-language documents
3. **Scanned Documents**: OCR is not performed; only extracts existing text

## Contributing

To add support for new file formats:

1. Create a new extraction method: `_extract_text_from_<format>()`
2. Add the format mapping in the `_extract_text()` method
3. Update this README with the new format
4. Add any required dependencies to the installation instructions