"""Document parser implementation using LlamaParse."""
from typing import Union, List
from tools.base import Tool


class DocumentParser(Tool):
    """
    Document parser for extracting structured content from various file formats.

    Supports 6 parsing modes with varying complexity and accuracy levels.
    Returns markdown-formatted text from parsed documents.

    Parsing Modes:
        - parse_page_without_llm: Fastest, basic text extraction
        - parse_page_with_llm: Standard mode, balanced speed/accuracy (default)
        - parse_page_with_agent: Premium mode for complex layouts
        - parse_page_with_layout_agent: Layout-aware with visual preservation
        - parse_document_with_llm: Document-level coherence
        - parse_document_with_agent: Maximum accuracy for complex multi-page docs
    """

    def __init__(
        self,
        api_key: str = "",
        num_workers: int = 4,
        verbose: bool = False,
        language: str = "en"
    ):
        """
        Initialize the document parser.

        Args:
            api_key: LlamaParse API key (or set LLAMA_CLOUD_API_KEY env var)
            num_workers: Number of parallel workers for batch processing
            verbose: Enable verbose logging
            language: Document language (e.g., 'en', 'fr', 'es', 'de')
        """
        super().__init__()
        self.api_key = api_key or self.require_env("LLAMA_CLOUD_API_KEY")
        self.num_workers = num_workers
        self.verbose = verbose
        self.language = language
        self._llama_parse = None

    def _get_parser(self, parse_mode: str, **kwargs):
        """
        Get or create LlamaParse instance with specified mode.

        Args:
            parse_mode: One of the 6 supported parsing modes
            **kwargs: Additional LlamaParse configuration options

        Returns:
            Configured LlamaParse instance
        """
        try:
            from llama_cloud_services import LlamaParse
        except ImportError:
            raise ImportError(
                "llama-cloud-services is required. "
                "Install: pip install llama-cloud-services"
            )

        # Merge configuration
        config = {
            "api_key": self.api_key,
            "base_url": "https://api.cloud.eu.llamaindex.ai",
            "num_workers": self.num_workers,
            "verbose": self.verbose,
            "language": self.language,
            "parse_mode": parse_mode,
        }
        config.update(kwargs)

        return LlamaParse(**config)

    def _validate_parse_mode(self, parse_mode: str) -> None:
        """
        Validate that the parse mode is supported.

        Args:
            parse_mode: The parsing mode to validate

        Raises:
            ValueError: If parse mode is not supported
        """
        valid_modes = [
            "parse_page_without_llm",
            "parse_page_with_llm",
            "parse_page_with_agent",
            "parse_page_with_layout_agent",
            "parse_document_with_llm",
            "parse_document_with_agent",
        ]

        if parse_mode not in valid_modes:
            raise ValueError(
                f"Invalid parse_mode: {parse_mode}. "
                f"Must be one of: {', '.join(valid_modes)}"
            )

    def _extract_markdown(self, result) -> str:
        """
        Extract markdown content from parse result.

        Args:
            result: LlamaParse JobResult object

        Returns:
            Markdown-formatted text
        """
        # Get markdown documents from result
        markdown_docs = result.get_markdown_documents(split_by_page=False)

        # Combine all documents into single markdown string
        if markdown_docs:
            return "\n\n".join(doc.text for doc in markdown_docs)
        return ""

    def parse(
        self,
        file_path: Union[str, List[str]],
        parse_mode: str = "parse_page_with_llm",
        **kwargs
    ) -> Union[str, List[str]]:
        """
        Parse document(s) and return markdown content.

        Args:
            file_path: Single file path or list of file paths
            parse_mode: Parsing mode to use (default: parse_page_with_llm)
            **kwargs: Additional LlamaParse configuration options
                     (e.g., high_res_ocr, adaptive_long_table, etc.)

        Returns:
            Markdown string for single file, or list of markdown strings for batch

        Raises:
            ValueError: If parse_mode is invalid
            ImportError: If llama-cloud-services is not installed
            FileNotFoundError: If file does not exist

        Example:
            >>> parser = DocumentParser(api_key="llx-...")
            >>> # Single file
            >>> markdown = parser.parse("document.pdf")
            >>> # Batch processing
            >>> markdowns = parser.parse(["file1.pdf", "file2.pdf"])
            >>> # With custom mode
            >>> markdown = parser.parse("complex.pdf", parse_mode="parse_page_with_agent")
        """
        self._validate_parse_mode(parse_mode)

        # Get configured parser
        llama_parser = self._get_parser(parse_mode, **kwargs)

        # Handle single file
        if isinstance(file_path, str):
            result = llama_parser.parse(file_path)
            return self._extract_markdown(result)

        # Handle batch processing
        results = llama_parser.parse(file_path)
        return [self._extract_markdown(result) for result in results]

    async def aparse(
        self,
        file_path: Union[str, List[str]],
        parse_mode: str = "parse_page_with_llm",
        **kwargs
    ) -> Union[str, List[str]]:
        """
        Asynchronously parse document(s) and return markdown content.

        Args:
            file_path: Single file path or list of file paths
            parse_mode: Parsing mode to use (default: parse_page_with_llm)
            **kwargs: Additional LlamaParse configuration options

        Returns:
            Markdown string for single file, or list of markdown strings for batch

        Raises:
            ValueError: If parse_mode is invalid
            ImportError: If llama-cloud-services is not installed
            FileNotFoundError: If file does not exist

        Example:
            >>> parser = DocumentParser(api_key="llx-...")
            >>> # Single file
            >>> markdown = await parser.aparse("document.pdf")
            >>> # Batch processing
            >>> markdowns = await parser.aparse(["file1.pdf", "file2.pdf"])
        """
        self._validate_parse_mode(parse_mode)

        # Get configured parser
        llama_parser = self._get_parser(parse_mode, **kwargs)

        # Handle single file
        if isinstance(file_path, str):
            result = await llama_parser.aparse(file_path)
            return self._extract_markdown(result)

        # Handle batch processing
        results = await llama_parser.aparse(file_path)
        return [self._extract_markdown(result) for result in results]
