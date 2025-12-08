# DocumentClassifier

A plug-and-play document classification tool that automatically categorizes documents and enables intelligent routing to specialized parsing workflows.

## Overview

`DocumentClassifier` identifies document types (invoices, receipts, contracts, resumes, etc.) and returns predictions with confidence scores and reasoning. This enables smart routing of documents to appropriate processing pipelines.

**Key Features:**
- Rule-based classification with AI
- Confidence scores and reasoning for predictions
- Batch processing support
- Synchronous and asynchronous operations
- Dictionary output for easy integration
- Built on the `Tool` base class architecture

---

## Installation

```bash
pip install llama-cloud-services llama-cloud
```

Set your API key as an environment variable:
```bash
export LLAMA_CLOUD_API_KEY="llx-..."
export LLAMA_CLOUD_PROJECT_ID="your-project-id"  # Optional
```

---

## Quick Start

### Basic Usage

```python
from tools.llamaparse.documentClassifier import DocumentClassifier

# Define classification rules
rules = [
    {
        'type': 'invoice',
        'description': 'Documents with invoice number, date, bill-to section, and line items with totals.'
    },
    {
        'type': 'receipt',
        'description': 'Short purchase receipts from POS systems with merchant, items, and total.'
    },
    {
        'type': 'contract',
        'description': 'Legal contracts with terms and conditions, signatures, and effective dates.'
    }
]

# Initialize classifier
classifier = DocumentClassifier(rules=rules)

# Classify single document
result = classifier.classify("document.pdf")
print(result['type'])        # 'invoice'
print(result['confidence'])  # 0.95
print(result['reasoning'])   # 'Document contains invoice number...'

# Classify batch
results = classifier.classify(["file1.pdf", "file2.pdf", "file3.pdf"])
for result in results:
    if result is not None:
        print(f"Type: {result['type']}, Confidence: {result['confidence']:.2%}")
```

### Asynchronous Usage

```python
from tools.llamaparse.documentClassifier import DocumentClassifier

# Initialize classifier
classifier = DocumentClassifier(rules=rules)

# Classify asynchronously
result = await classifier.aclassify("document.pdf")

# Batch classification
results = await classifier.aclassify(["file1.pdf", "file2.pdf"])
```

---

## Configuration

### Initialization Parameters

```python
classifier = DocumentClassifier(
    rules=[...],                # Required: Classification rules
    api_key="llx-...",          # Optional if LLAMA_CLOUD_API_KEY is set
    project_id="project-123",   # Optional if LLAMA_CLOUD_PROJECT_ID is set
    language="en",              # Document language (en, fr, es, de, etc.)
    max_pages=5,                # Optional: parse only first N pages
    target_pages=[1, 2, 3]      # Optional: parse specific pages (1-indexed)
)
```

**Parameters:**
- **rules** (List[Dict]): **Required**. Classification rules (see Rules section)
- **api_key** (str): LlamaParse API key. Falls back to `LLAMA_CLOUD_API_KEY` env var
- **project_id** (str): LlamaCloud project ID. Falls back to `LLAMA_CLOUD_PROJECT_ID` env var
- **language** (str): Document language for optimal OCR/parsing (default: "en")
- **max_pages** (int, optional): Limit parsing to first N pages
- **target_pages** (List[int], optional): Parse only specific pages (cannot combine with max_pages)

> **Note**: Use `LanguageDetector` to automatically detect document language before classification.

---

## Classification Rules

Rules define the document types you want to identify. Each rule must have:
- **type**: Unique identifier for the document type (string)
- **description**: Detailed characteristics that distinguish this type (string)

### Rule Structure

```python
rule = {
    'type': 'document_type_name',
    'description': 'Detailed description of what characterizes this document type. '
                   'Include key features, typical content, and distinguishing elements.'
}
```

### Writing Effective Rules

1. **Be Specific**: Include concrete features that distinguish the type
2. **Be Distinctive**: Avoid overlapping characteristics between types
3. **Be Detailed**: Provide context about layout, content, and structure
4. **Use Examples**: Mention typical elements found in the document type

---

## Example Rule Sets

### Financial Documents

```python
financial_rules = [
    {
        'type': 'invoice',
        'description': 'Documents that contain an invoice number, invoice date, '
                       'bill-to section, and line items with quantities, prices, and totals. '
                       'Usually includes payment terms and vendor information.'
    },
    {
        'type': 'receipt',
        'description': 'Short purchase receipts, typically from POS systems, '
                       'with merchant name, purchased items, and total amount. '
                       'Often a single page with transaction date and payment method.'
    },
    {
        'type': 'bank_statement',
        'description': 'Financial statements showing account transactions, balances, '
                       'account numbers, and date ranges. Contains list of debits and credits '
                       'with running balance.'
    },
    {
        'type': 'tax_document',
        'description': 'Tax forms such as W-2, 1099, or tax returns with tax year, '
                       'taxpayer information, income amounts, and tax calculations.'
    }
]

classifier = DocumentClassifier(rules=financial_rules)
```

### HR Documents

```python
hr_rules = [
    {
        'type': 'resume',
        'description': 'Documents containing work experience with job titles and dates, '
                       'education history, skills section, and contact information. '
                       'Often includes summary or objective statement.'
    },
    {
        'type': 'job_description',
        'description': 'Documents describing job requirements, responsibilities, '
                       'qualifications, and company information. Includes job title, '
                       'department, and often salary range or benefits.'
    },
    {
        'type': 'offer_letter',
        'description': 'Formal employment offers with position title, compensation details, '
                       'start date, benefits information, and acceptance instructions. '
                       'Usually addressed to specific candidate.'
    },
    {
        'type': 'performance_review',
        'description': 'Employee evaluation documents with performance ratings, goals, '
                       'achievements, areas for improvement, and manager feedback. '
                       'Includes review period and employee information.'
    }
]

classifier = DocumentClassifier(rules=hr_rules)
```

### Legal Documents

```python
legal_rules = [
    {
        'type': 'contract',
        'description': 'Legal contracts with terms and conditions, multiple parties, '
                       'signatures, effective dates, and legal clauses. Contains obligations, '
                       'rights, and termination conditions.'
    },
    {
        'type': 'nda',
        'description': 'Non-disclosure agreements specifically focused on confidentiality '
                       'obligations, definition of confidential information, and disclosure '
                       'restrictions. Usually shorter than general contracts.'
    },
    {
        'type': 'agreement',
        'description': 'Formal agreements between parties covering specific arrangements '
                       'such as service agreements, partnership agreements, or lease agreements. '
                       'Contains specific terms, duration, and party obligations.'
    }
]

classifier = DocumentClassifier(rules=legal_rules)
```

---

## Classification Output

The `classify()` method returns a dictionary with the following structure:

```python
result = {
    'type': 'invoice',                    # Classified document type
    'confidence': 0.95,                   # Confidence score (0.0 - 1.0)
    'reasoning': 'Document contains...',  # Explanation for classification
    'file_id': '/path/to/document.pdf'   # Original file path
}
```

**Fields:**
- **type** (str): The classified document type matching one of your rules
- **confidence** (float): Prediction confidence from 0.0 to 1.0
- **reasoning** (str): AI-generated explanation for the classification
- **file_id** (str): Original file identifier/path

**Failed Classifications:**
For batch processing, failed classifications return `None`:
```python
results = classifier.classify(["file1.pdf", "file2.pdf"])
# results might be: [{'type': 'invoice', ...}, None]  # file2.pdf failed
```

---

## Batch Processing

Process multiple documents efficiently:

```python
# Initialize classifier
classifier = DocumentClassifier(rules=rules)

# Synchronous batch
file_paths = ["doc1.pdf", "doc2.pdf", "doc3.pdf"]
results = classifier.classify(file_paths)

for result in results:
    if result is not None:
        print(f"File: {result['file_id']}")
        print(f"Type: {result['type']}")
        print(f"Confidence: {result['confidence']:.2%}")
        print(f"Reasoning: {result['reasoning']}")
        print("---")
    else:
        print("Classification failed")

# Asynchronous batch
results = await classifier.aclassify(file_paths)
```

---

## Integration Patterns

### With DocumentParser

Route documents to appropriate parsing modes based on classification:

```python
from tools.llamaparse.documentClassifier import DocumentClassifier
from tools.llamaparse.documentParser import DocumentParser

# Define rules
rules = [
    {'type': 'financial_report', 'description': '...'},
    {'type': 'simple_invoice', 'description': '...'},
    {'type': 'contract', 'description': '...'}
]

# Initialize tools
classifier = DocumentClassifier(rules=rules)
parser = DocumentParser()

# Classify document
classification = classifier.classify("document.pdf")

if classification is None:
    print("Classification failed")
else:
    # Route to appropriate parsing mode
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
    elif classification['type'] == 'contract':
        markdown = parser.parse(
            "document.pdf",
            parse_mode="parse_document_with_llm"
        )
```

### With LanguageDetector

Automatically detect language before classification:

```python
from tools.languageDetection import LanguageDetector
from tools.llamaparse.documentClassifier import DocumentClassifier

# Detect language
detector = LanguageDetector()
language = detector.detect("document.pdf")

# Classify with detected language
classifier = DocumentClassifier(
    rules=rules,
    language=language
)
result = classifier.classify("document.pdf")
```

### In Processing Pipeline

```python
from tools.llamaparse.documentClassifier import DocumentClassifier
from tools.llamaparse.documentParser import DocumentParser

def process_documents(file_paths: list) -> dict:
    """Classify and parse documents with appropriate strategies."""
    classifier = DocumentClassifier(rules=rules)
    parser = DocumentParser()

    results = {
        'invoices': [],
        'receipts': [],
        'contracts': [],
        'other': []
    }

    # Classify all documents
    classifications = classifier.classify(file_paths)

    # Process each document based on type
    for file_path, classification in zip(file_paths, classifications):
        if classification is None:
            results['other'].append(file_path)
            continue

        doc_type = classification['type']
        confidence = classification['confidence']

        # Only process high-confidence classifications
        if confidence < 0.7:
            results['other'].append(file_path)
            continue

        # Parse with appropriate mode
        if doc_type == 'invoice':
            markdown = parser.parse(file_path, parse_mode="parse_page_with_agent")
            results['invoices'].append({'file': file_path, 'markdown': markdown})

        elif doc_type == 'receipt':
            markdown = parser.parse(file_path, parse_mode="parse_page_with_llm")
            results['receipts'].append({'file': file_path, 'markdown': markdown})

        elif doc_type == 'contract':
            markdown = parser.parse(file_path, parse_mode="parse_document_with_llm")
            results['contracts'].append({'file': file_path, 'markdown': markdown})

    return results

# Use in workflow
file_list = ["doc1.pdf", "doc2.pdf", "doc3.pdf"]
processed = process_documents(file_list)
```

---

## Error Handling

```python
from tools.llamaparse.documentClassifier import DocumentClassifier

rules = [
    {'type': 'invoice', 'description': '...'},
    {'type': 'receipt', 'description': '...'}
]

try:
    classifier = DocumentClassifier(rules=rules)
    result = classifier.classify("document.pdf")

    if result is None:
        print("Classification failed - document could not be processed")
    else:
        print(f"Type: {result['type']}")
        print(f"Confidence: {result['confidence']:.2%}")

        # Check confidence threshold
        if result['confidence'] < 0.8:
            print("Warning: Low confidence classification")

except ValueError as e:
    print(f"Configuration error: {e}")

except ImportError as e:
    print(f"Missing dependency: {e}")

except FileNotFoundError as e:
    print(f"File not found: {e}")

except Exception as e:
    print(f"Classification error: {e}")
```

---

## Best Practices

1. **Write Clear Rule Descriptions**
   - Be specific about distinguishing features
   - Include typical content and layout characteristics
   - Avoid vague or overlapping descriptions

2. **Test with Representative Samples**
   - Use diverse examples of each document type
   - Include edge cases and variations
   - Validate with real-world documents

3. **Monitor Confidence Scores**
   - Set confidence thresholds for automated routing (e.g., 0.7 or 0.8)
   - Review low-confidence classifications manually
   - Refine rules when confidence is consistently low

4. **Handle Failed Classifications**
   - Always check for `None` results in production
   - Implement fallback strategies for unclassified documents
   - Log failures for analysis and rule improvement

5. **Optimize for Your Use Case**
   - Use `max_pages` to speed up classification for long documents
   - Use `target_pages` to focus on key pages (e.g., first page for headers)
   - Adjust `language` parameter for better OCR accuracy

6. **Iterate on Rules**
   - Refine descriptions based on classification results
   - Add new rules as document types evolve
   - Remove or merge rules that cause confusion

---

## Language Support

Map detected language codes to classifier:

```python
from tools.languageDetection import LanguageDetector
from tools.llamaparse.documentClassifier import DocumentClassifier

# Detect language
detector = LanguageDetector()
detected_lang = detector.detect("document.pdf")  # Returns 'en', 'fr', etc.

# Supported languages
supported_languages = ['en', 'es', 'fr', 'de']

if detected_lang in supported_languages:
    classifier = DocumentClassifier(
        rules=rules,
        language=detected_lang
    )
else:
    # Fall back to English
    classifier = DocumentClassifier(
        rules=rules,
        language='en'
    )

result = classifier.classify("document.pdf")
```

---

## Architecture

`DocumentClassifier` follows the tools repository architecture:

- **Inherits from Tool**: Automatic environment variable loading
- **Lazy Loading**: LlamaCloud clients are created only when needed
- **Plug-and-Play**: Minimal configuration required
- **Extensible**: Easy to integrate into custom workflows

---

## API Reference

### DocumentClassifier

Main class for document classification.

#### Constructor

```python
DocumentClassifier(
    rules: List[Dict[str, str]],
    api_key: str = "",
    project_id: str = "",
    language: str = "en",
    max_pages: Optional[int] = None,
    target_pages: Optional[List[int]] = None
)
```

#### Methods

**classify(file_path)**

Synchronously classify document(s).

- **Parameters:**
  - `file_path` (str | List[str]): Single file path or list of paths

- **Returns:**
  - Single file: Dict with type, confidence, reasoning, file_id
  - Batch: List[Dict] (None for failed classifications)

**aclassify(file_path)**

Asynchronously classify document(s).

- **Parameters:** Same as `classify()`
- **Returns:** Same as `classify()`

---

## Additional Resources

- **LlamaParse Documentation**: https://developers.llamaindex.ai/python/cloud/llamaparse/
- **API Key**: Contact your administrator or visit the LlamaIndex dashboard
- **Base Tool Class**: See `tools/docs/CLAUDE.md` for architecture details
