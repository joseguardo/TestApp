"""Minimalistic document processing pipeline example."""
from tools.languageDetection import LanguageDetector
from tools.llamaparse.documentClassifier import DocumentClassifier
from tools.llamaparse.documentParser import DocumentParser
import pypdf
import tempfile
import os


def test_pipeline():
    """Example document processing pipeline."""
    # Define classification rules
    rules = [
        {
            'type': 'financial_report',
            'description': 'Complex financial documents with tables, charts, and multi-page analysis.'
        },

        {
            'type': 'contract',
            'description': 'Legal contracts with terms, conditions, and signatures spanning multiple pages.'
        },
    ]

    # Process document
    file_path = "testData/infoMemo.pdf"

    # 1. Detect language
    detector = LanguageDetector()
    language = detector.detect(file_path)
    print(f"Detected language: {language}")

    # 2. Classify document
    classifier = DocumentClassifier(rules=rules, language=language)
    classification = classifier.classify(file_path)

    if classification is None:
        print("Classification failed")
        exit(1)

    print(f"Document type: {classification['type']}")
    print(f"Confidence: {classification['confidence']:.2%}")
    print(f"Reasoning: {classification['reasoning']}")

    # 3. Route to appropriate parser mode
    parser = DocumentParser(language=language)

    #if classification['type'] == 'financial_report':
        # Complex documents need agent mode
        #markdown = parser.parse(file_path, parse_mode="parse_page_with_agent")

    #elif classification['type'] == 'simple_invoice':
        # Standard documents use default LLM mode
        #markdown = parser.parse(file_path, parse_mode="parse_page_with_llm")

    #elif classification['type'] == 'contract':
        # Multi-page documents need document-level coherence
        #markdown = parser.parse(file_path, parse_mode="parse_document_with_llm")

    #elif classification['type'] == 'receipt':
        # Simple receipts can use fast mode
        #markdown = parser.parse(file_path, parse_mode="parse_page_with_llm")

    #else:
        # Fallback to default mode
        #markdown = parser.parse(file_path)
    
    markdown = parser.parse(file_path, parse_mode="parse_document_with_agent")

    # 4. Use the parsed markdown
    print(f"\nParsed {len(markdown)} characters of markdown content")
    print(f"First 200 characters:\n{markdown[:200]}...")

    # Save to file inside the testData/output folder
    output_folder = "testData/output"
    os.makedirs(output_folder, exist_ok=True) # Ensure output folder exists
    output_file = os.path.join(output_folder, "infoMemo_agentparsed.md")
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(markdown)

    print(f"\nSaved to: {output_file}")

def test_pipeline_organigrama_corporativo(file_path: str, target_page_index: int = 0):
    """Test parsing a specific page from a document."""
    
    reader = pypdf.PdfReader(file_path)
    writer = pypdf.PdfWriter()
    # Add the page at target_page_index but rotated correctly
    writer.add_page(reader.pages[target_page_index].rotate(90))
    fd, temp_path = tempfile.mkstemp(suffix=".pdf")
    parser = DocumentParser(language="en")
    try:
        with os.fdopen(fd, 'wb') as tmp_file:
            writer.write(tmp_file)
        markdown = parser.parse(temp_path, parse_mode="parse_page_with_agent")
        print(f"\nParsed {len(markdown)} characters of markdown content")
        print(f"First 200 characters:\n{markdown}...")
    finally:
        if os.path.exists(temp_path):
            os.unlink(temp_path)


if __name__ == "__main__":
    test_pipeline()
    # Example of testing a specific page parsing
