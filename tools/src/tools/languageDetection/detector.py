"""Language detection implementation for document files."""
import os
from pathlib import Path
from tools.base import Tool


class LanguageDetector(Tool):
    """
    Detects the language of document files.

    Supported formats: PDF, DOCX, XLSX, PPTX
    Returns ISO 639-1 language codes (e.g., 'en', 'fr', 'es', 'de')
    """

    def __init__(self):
        """Initialize the language detector."""
        super().__init__()
        self._langdetect = None
        self._ensure_dependencies()

    def _ensure_dependencies(self) -> None:
        """Lazy load dependencies to improve startup time."""
        pass

    def _extract_text_from_pdf(self, file_path: str) -> str:
        """Extract text from PDF file."""
        try:
            import PyPDF2
            text = []
            with open(file_path, 'rb') as file:
                reader = PyPDF2.PdfReader(file)
                for page in reader.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text.append(page_text)
            return ' '.join(text)
        except ImportError:
            raise ImportError("PyPDF2 is required for PDF files. Install: pip install PyPDF2")

    def _extract_text_from_docx(self, file_path: str) -> str:
        """Extract text from DOCX file."""
        try:
            from docx import Document
            doc = Document(file_path)
            text = []
            for paragraph in doc.paragraphs:
                if paragraph.text:
                    text.append(paragraph.text)
            return ' '.join(text)
        except ImportError:
            raise ImportError("python-docx is required for DOCX files. Install: pip install python-docx")

    def _extract_text_from_xlsx(self, file_path: str) -> str:
        """Extract text from XLSX file."""
        try:
            from openpyxl import load_workbook
            workbook = load_workbook(file_path, data_only=True)
            text = []
            for sheet in workbook.worksheets:
                for row in sheet.iter_rows(values_only=True):
                    for cell in row:
                        if cell is not None and str(cell).strip():
                            text.append(str(cell))
            return ' '.join(text)
        except ImportError:
            raise ImportError("openpyxl is required for XLSX files. Install: pip install openpyxl")

    def _extract_text_from_pptx(self, file_path: str) -> str:
        """Extract text from PPTX file."""
        try:
            from pptx import Presentation
            prs = Presentation(file_path)
            text = []
            for slide in prs.slides:
                for shape in slide.shapes:
                    if hasattr(shape, "text") and shape.text:
                        text.append(shape.text)
            return ' '.join(text)
        except ImportError:
            raise ImportError("python-pptx is required for PPTX files. Install: pip install python-pptx")


    def _extract_text(self, file_path: str) -> str:
        """
        Extract text from a file based on its extension.

        Args:
            file_path: Path to the file

        Returns:
            Extracted text content

        Raises:
            ValueError: If file format is not supported
            FileNotFoundError: If file does not exist
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")

        extension = Path(file_path).suffix.lower()

        extractors = {
            '.pdf': self._extract_text_from_pdf,
            '.docx': self._extract_text_from_docx,
            '.xlsx': self._extract_text_from_xlsx,
            '.pptx': self._extract_text_from_pptx,
        }

        extractor = extractors.get(extension)
        if not extractor:
            raise ValueError(
                f"Unsupported file format: {extension}. "
                f"Supported formats: {', '.join(extractors.keys())}"
            )

        return extractor(file_path)

    def _detect_language_from_text(self, text: str) -> str:
        """
        Detect language from text using langdetect.

        Args:
            text: Text content to analyze

        Returns:
            ISO 639-1 language code (e.g., 'en', 'fr')

        Raises:
            ValueError: If text is empty or language cannot be detected
        """
        if not text or not text.strip():
            raise ValueError("No text content found in file")

        try:
            from langdetect import detect, LangDetectException
            language_code = detect(text)
            return language_code
        except ImportError:
            raise ImportError("langdetect is required. Install: pip install langdetect")
        except LangDetectException as e:
            raise ValueError(f"Could not detect language: {str(e)}")

    def detect(self, file_path: str) -> str:
        """
        Detect the language of a document file.

        Args:
            file_path: Path to the document file

        Returns:
            ISO 639-1 language code (e.g., 'en', 'fr', 'es', 'de')

        Raises:
            FileNotFoundError: If the file does not exist
            ValueError: If the file format is unsupported or language cannot be detected
            ImportError: If required dependencies are not installed

        Example:
            >>> detector = LanguageDetector()
            >>> language = detector.detect("document.pdf")
            >>> print(language)  # Output: 'en'
        """
        text = self._extract_text(file_path)
        language = self._detect_language_from_text(text)
        return language