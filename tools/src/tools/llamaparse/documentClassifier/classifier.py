"""Document classifier implementation using LlamaParse."""
from typing import List, Dict, Union, Optional
from tools.base import Tool


class DocumentClassifier(Tool):
    """
    Document classifier for automatically categorizing documents.

    Identifies document types (invoices, receipts, contracts, resumes, etc.)
    and returns predictions with confidence scores and reasoning.
    Enables intelligent routing to specialized parsing workflows.
    """

    def __init__(
        self,
        rules: List[Dict[str, str]],
        api_key: str = "",
        project_id: str = "",
        language: str = "en",
        max_pages: Optional[int] = None,
        target_pages: Optional[List[int]] = None
    ):
        """
        Initialize the document classifier.

        Args:
            rules: List of classification rules. Each rule is a dict with:
                   - 'type': Unique identifier for document type
                   - 'description': Detailed characteristics of the type
            api_key: LlamaParse API key (or set LLAMA_CLOUD_API_KEY env var)
            project_id: LlamaCloud project ID (or set LLAMA_CLOUD_PROJECT_ID env var)
            language: Document language (e.g., 'en', 'fr', 'es', 'de')
            max_pages: Maximum pages to parse during classification (optional)
            target_pages: Specific pages to parse (1-indexed, optional)

        Example:
            >>> rules = [
            ...     {
            ...         'type': 'invoice',
            ...         'description': 'Documents with invoice number, date, and line items'
            ...     },
            ...     {
            ...         'type': 'receipt',
            ...         'description': 'Short purchase receipts from POS systems'
            ...     }
            ... ]
            >>> classifier = DocumentClassifier(rules=rules)
        """
        super().__init__()

        if not rules:
            raise ValueError("At least one classification rule must be provided")

        self.rules = rules
        self.api_key = api_key or self.require_env("LLAMA_CLOUD_API_KEY")
        self.project_id = project_id or self.get_env("LLAMA_CLOUD_PROJECT_ID", "")
        self.language = language
        self.max_pages = max_pages
        self.target_pages = target_pages

        # Validate that max_pages and target_pages are not both set
        if self.max_pages is not None and self.target_pages is not None:
            raise ValueError("Cannot use both max_pages and target_pages")

        self._client = None
        self._classify_client = None

    def _get_classify_client(self):
        """
        Get or create the ClassifyClient instance.

        Returns:
            Configured ClassifyClient instance

        Raises:
            ImportError: If required packages are not installed
        """
        if self._classify_client is not None:
            return self._classify_client

        try:
            from llama_cloud.client import AsyncLlamaCloud
            from llama_cloud_services.beta.classifier.client import ClassifyClient
        except ImportError:
            raise ImportError(
                "llama-cloud-services and llama-cloud are required. "
                "Install: pip install llama-cloud-services llama-cloud"
            )

        # Initialize LlamaCloud client
        self._client = AsyncLlamaCloud(token=self.api_key, base_url="https://api.cloud.eu.llamaindex.ai")

        # Create ClassifyClient
        self._classify_client = ClassifyClient(
            self._client,
            project_id=self.project_id
        )

        return self._classify_client

    def _create_classifier_rules(self):
        """
        Convert rules dictionaries to ClassifierRule objects.

        Returns:
            List of ClassifierRule objects
        """
        try:
            from llama_cloud.types import ClassifierRule
        except ImportError:
            raise ImportError(
                "llama-cloud is required. Install: pip install llama-cloud"
            )

        return [
            ClassifierRule(type=rule['type'], description=rule['description'])
            for rule in self.rules
        ]

    def _create_parsing_configuration(self):
        """
        Create ClassifyParsingConfiguration object.

        Returns:
            ClassifyParsingConfiguration object
        """
        try:
            from llama_cloud.types import ClassifyParsingConfiguration, ParserLanguages
        except ImportError:
            raise ImportError(
                "llama-cloud is required. Install: pip install llama-cloud"
            )

        # Map language string to ParserLanguages enum
        language_map = {
            'en': ParserLanguages.EN,
            'es': ParserLanguages.ES,
            'fr': ParserLanguages.FR,
            'de': ParserLanguages.DE,
        }

        lang = language_map.get(self.language.lower(), ParserLanguages.EN)

        # Build configuration
        config = {'lang': lang}

        if self.max_pages is not None:
            config['max_pages'] = self.max_pages

        if self.target_pages is not None:
            config['target_pages'] = self.target_pages

        return ClassifyParsingConfiguration(**config)

    def _format_result(self, item) -> Optional[Dict[str, any]]:
        """
        Format classification result item to dictionary.

        Args:
            item: Classification result item

        Returns:
            Dictionary with type, confidence, reasoning, and file_id
            None if classification failed
        """
        if item.result is None:
            return None

        return {
            'type': item.result.type,
            'confidence': item.result.confidence,
            'reasoning': item.result.reasoning,
            'file_id': item.file_id
        }

    def classify(
        self,
        file_path: Union[str, List[str]]
    ) -> Union[Dict[str, any], List[Dict[str, any]]]:
        """
        Classify document(s) and return prediction(s).

        Args:
            file_path: Single file path or list of file paths

        Returns:
            For single file: Dictionary with type, confidence, reasoning, file_id
            For batch: List of dictionaries (None for failed classifications)

        Raises:
            ValueError: If no rules provided or invalid configuration
            ImportError: If required packages are not installed
            FileNotFoundError: If file does not exist

        Example:
            >>> classifier = DocumentClassifier(rules=[...])
            >>> # Single file
            >>> result = classifier.classify("document.pdf")
            >>> print(result['type'])  # 'invoice'
            >>> print(result['confidence'])  # 0.95
            >>> # Batch
            >>> results = classifier.classify(["file1.pdf", "file2.pdf"])
        """
        classify_client = self._get_classify_client()
        rules = self._create_classifier_rules()
        parsing_config = self._create_parsing_configuration()

        # Convert single file to list for uniform processing
        is_single = isinstance(file_path, str)
        file_paths = [file_path] if is_single else file_path

        # Classify documents
        results = classify_client.classify_file_paths(
            rules=rules,
            file_input_paths=file_paths,
            parsing_configuration=parsing_config
        )

        # Format results
        formatted_results = [
            self._format_result(item) for item in results.items
        ]

        # Return single result or list
        return formatted_results[0] if is_single else formatted_results

    async def aclassify(
        self,
        file_path: Union[str, List[str]]
    ) -> Union[Dict[str, any], List[Dict[str, any]]]:
        """
        Asynchronously classify document(s) and return prediction(s).

        Args:
            file_path: Single file path or list of file paths

        Returns:
            For single file: Dictionary with type, confidence, reasoning, file_id
            For batch: List of dictionaries (None for failed classifications)

        Raises:
            ValueError: If no rules provided or invalid configuration
            ImportError: If required packages are not installed
            FileNotFoundError: If file does not exist

        Example:
            >>> classifier = DocumentClassifier(rules=[...])
            >>> # Single file
            >>> result = await classifier.aclassify("document.pdf")
            >>> # Batch
            >>> results = await classifier.aclassify(["file1.pdf", "file2.pdf"])
        """
        classify_client = self._get_classify_client()
        rules = self._create_classifier_rules()
        parsing_config = self._create_parsing_configuration()

        # Convert single file to list for uniform processing
        is_single = isinstance(file_path, str)
        file_paths = [file_path] if is_single else file_path

        # Classify documents asynchronously
        results = await classify_client.aclassify_file_paths(
            rules=rules,
            file_input_paths=file_paths,
            parsing_configuration=parsing_config
        )

        # Format results
        formatted_results = [
            self._format_result(item) for item in results.items
        ]

        # Return single result or list
        return formatted_results[0] if is_single else formatted_results
