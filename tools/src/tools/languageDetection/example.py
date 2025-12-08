"""Example usage of the LanguageDetector tool."""
from tools.languageDetection import LanguageDetector


def main():
    """Demonstrate language detection on various file types."""
    # Initialize the detector
    detector = LanguageDetector()

    # Example files to test (replace with actual file paths)
    test_files = [
        "sample.pdf",
        "document.docx",
        "spreadsheet.xlsx",
        "presentation.pptx"
    ]

    print("Language Detection Examples")
    print("=" * 50)

    for file_path in test_files:
        try:
            # Detect language
            language = detector.detect(file_path)
            print(f"File: {file_path}")
            print(f"Detected Language: {language}")
            print("-" * 50)

        except FileNotFoundError:
            print(f"File not found: {file_path}")
            print("-" * 50)

        except ValueError as e:
            print(f"Error processing {file_path}: {e}")
            print("-" * 50)

        except ImportError as e:
            print(f"Missing dependency for {file_path}: {e}")
            print("-" * 50)


def detect_single_file(file_path: str) -> str:
    """
    Detect language of a single file.

    Args:
        file_path: Path to the document file

    Returns:
        ISO 639-1 language code (e.g., 'en', 'fr')
    """
    detector = LanguageDetector()
    return detector.detect(file_path)


if __name__ == "__main__":
    main()