"""Tool for chunking documents based on index and markdown headers."""
import re
from typing import Dict, List, Tuple, Optional
from rapidfuzz import fuzz
from tools.base import Tool
from tools.models.models import IndexRetrieval, IndexSubIndex
from tools.chunking.models import DocumentChunk, ChunkingMetadata, ChunkingResult


class ChunkingTool(Tool):
    """
    Tool for chunking documents based on extracted index and markdown headers.

    This tool takes a parsed markdown document and an index structure,
    then splits the document into meaningful chunks based on main headers (#).
    """

    def __init__(self, fuzzy_threshold: float = 85.0):
        """
        Initialize the chunking tool.

        Args:
            fuzzy_threshold: Minimum similarity score (0-100) for fuzzy matching.
                           Default is 85.0.
        """
        super().__init__()
        self.fuzzy_threshold = fuzzy_threshold

    def chunk_document(
        self,
        markdown_content: str,
        index: IndexRetrieval,
        include_subsections: bool = False
    ) -> ChunkingResult:
        """
        Chunk a markdown document based on the provided index.

        Args:
            markdown_content: The parsed markdown document as a string
            index: The extracted index structure
            include_subsections: Whether to chunk subsections within main sections

        Returns:
            ChunkingResult containing chunks and metadata

        Raises:
            ValueError: If markdown_content is empty or index has no elements
        """
        # Step 1: Validate inputs
        self._validate_inputs(markdown_content, index)

        # Step 2: Chunk main sections
        chunks, unmatched_main = self._chunk_main_sections(markdown_content, index)

        # Step 3: Chunk subsections if requested
        unmatched_sub = []
        if include_subsections:
            chunks = self._chunk_subsections(chunks, index)
            unmatched_sub = self._get_unmatched_subsections(chunks, index)

        # Step 4: Build metadata
        metadata = self._build_metadata(
            chunks,
            unmatched_main,
            unmatched_sub
        )

        return ChunkingResult(chunks=chunks, metadata=metadata)

    def _chunk_main_sections(
        self,
        markdown_content: str,
        index: IndexRetrieval
    ) -> Tuple[List[DocumentChunk], List[str]]:
        """
        Chunk document by main sections.

        Args:
            markdown_content: The parsed markdown document
            index: The extracted index structure

        Returns:
            Tuple of (chunks, unmatched_elements)
        """
        # Extract main headers from markdown
        headers = self._extract_main_headers(markdown_content)

        # Match index elements to headers
        matched_headers, unmatched_elements = self._match_index_to_headers(
            index.index_elements,
            headers
        )

        # Create chunks
        chunks = self._create_chunks(
            markdown_content,
            matched_headers,
            headers
        )

        return chunks, unmatched_elements

    def _validate_inputs(self, markdown_content: str, index: IndexRetrieval) -> None:
        """
        Validate input parameters.

        Args:
            markdown_content: The markdown document
            index: The index structure

        Raises:
            ValueError: If inputs are invalid
        """
        if not markdown_content or not markdown_content.strip():
            raise ValueError("Markdown content cannot be empty")

        if not index.index_elements:
            raise ValueError("Index must contain at least one index element")

    def _extract_main_headers(self, markdown_content: str) -> List[Tuple[int, str]]:
        """
        Extract all main headers (lines starting with single #) from markdown.

        Args:
            markdown_content: The markdown document

        Returns:
            List of tuples containing (line_number, header_text)
        """
        headers = []
        lines = markdown_content.split('\n')

        # Regex pattern: line starts with single # followed by space
        pattern = re.compile(r'^#\s+(.+)$')

        for line_num, line in enumerate(lines):
            match = pattern.match(line)
            if match:
                header_text = match.group(1).strip()
                headers.append((line_num, header_text))

        return headers

    def _match_index_to_headers(
        self,
        index_elements: List[str],
        headers: List[Tuple[int, str]]
    ) -> Tuple[Dict[str, Tuple[int, str]], List[str]]:
        """
        Match index elements to markdown headers using exact then fuzzy matching.

        Args:
            index_elements: List of index elements to match
            headers: List of (line_number, header_text) tuples

        Returns:
            Tuple of:
                - Dict mapping index_element to (line_number, header_text)
                - List of unmatched index elements
        """
        matched = {}
        unmatched = []

        for index_element in index_elements:
            match_found = False
            normalized_index = index_element.strip().lower()

            # Phase 1: Exact matching
            for line_num, header_text in headers:
                normalized_header = header_text.strip().lower()
                if normalized_index == normalized_header:
                    matched[index_element] = (line_num, header_text)
                    match_found = True
                    break

            # Phase 2: Fuzzy matching fallback
            if not match_found:
                best_match = None
                best_score = 0

                for line_num, header_text in headers:
                    score = fuzz.ratio(normalized_index, header_text.strip().lower())
                    if score > best_score:
                        best_score = score
                        best_match = (line_num, header_text)

                if best_score >= self.fuzzy_threshold:
                    matched[index_element] = best_match
                    match_found = True

            if not match_found:
                unmatched.append(index_element)

        return matched, unmatched

    def _sanitize_chunk_name(self, text: str, prefix: str = "") -> str:
        """
        Sanitize chunk name by replacing spaces with underscores.

        Args:
            text: Text to sanitize
            prefix: Optional prefix (e.g., "0" for intro)

        Returns:
            Sanitized chunk name
        """
        # Replace spaces with underscores
        sanitized = text.replace(" ", "_")

        if prefix:
            return f"{prefix}_{sanitized}"

        return sanitized

    def _create_chunks(
        self,
        markdown_content: str,
        matched_headers: Dict[str, Tuple[int, str]],
        all_headers: List[Tuple[int, str]]
    ) -> List[DocumentChunk]:
        """
        Create document chunks based on matched headers.

        Args:
            markdown_content: The full markdown document
            matched_headers: Dict mapping index_element to (line_number, header_text)
            all_headers: All extracted headers for determining chunk boundaries

        Returns:
            List of DocumentChunk objects
        """
        chunks = []
        lines = markdown_content.split('\n')

        # Sort matched headers by line number
        sorted_matches = sorted(
            matched_headers.items(),
            key=lambda x: x[1][0]
        )

        # Handle intro chunk (content before first matched header)
        if sorted_matches:
            first_match_line = sorted_matches[0][1][0]
            if first_match_line > 0:
                intro_content = '\n'.join(lines[:first_match_line]).strip()
                if intro_content:
                    chunks.append(DocumentChunk(
                        chunk_name="0_Intro",
                        content=intro_content,
                        original_index_element=None,
                        start_line=0,
                        end_line=first_match_line - 1
                    ))
        else:
            # No matches found, entire document is intro
            intro_content = markdown_content.strip()
            if intro_content:
                chunks.append(DocumentChunk(
                    chunk_name="0_Intro",
                    content=intro_content,
                    original_index_element=None,
                    start_line=0,
                    end_line=len(lines) - 1
                ))
            return chunks

        # Create main chunks
        for i, (index_element, (line_num, header_text)) in enumerate(sorted_matches):
            start_line = line_num

            # Determine end line (before next matched header or EOF)
            if i + 1 < len(sorted_matches):
                end_line = sorted_matches[i + 1][1][0] - 1
            else:
                end_line = len(lines) - 1

            # Extract content (including header line)
            content = '\n'.join(lines[start_line:end_line + 1]).strip()

            # Sanitize chunk name
            chunk_name = self._sanitize_chunk_name(index_element)

            chunks.append(DocumentChunk(
                chunk_name=chunk_name,
                content=content,
                original_index_element=index_element,
                start_line=start_line,
                end_line=end_line
            ))

        return chunks

    def _chunk_subsections(
        self,
        main_chunks: List[DocumentChunk],
        index: IndexRetrieval
    ) -> List[DocumentChunk]:
        """
        Chunk subsections within main chunks.

        Args:
            main_chunks: List of main level chunks
            index: The extracted index structure with subsection information

        Returns:
            List of chunks with populated sub_chunks
        """
        for main_chunk in main_chunks:
            # Skip intro chunk
            if main_chunk.chunk_name == "0_Intro":
                continue

            # Find corresponding subsection index
            sub_index = self._find_subsection_index(main_chunk, index)
            if not sub_index or not sub_index.sub_index_elements:
                continue

            # Extract headers from chunk content only
            headers = self._extract_headers_from_content(main_chunk.content)
            if not headers:
                continue

            # Match subsection elements to headers
            matched_headers, _ = self._match_index_to_headers(
                sub_index.sub_index_elements,
                headers
            )

            if not matched_headers:
                continue

            # Create sub-chunks
            sub_chunks = self._create_sub_chunks(
                main_chunk,
                matched_headers,
                headers
            )

            main_chunk.sub_chunks = sub_chunks

        return main_chunks

    def _find_subsection_index(
        self,
        main_chunk: DocumentChunk,
        index: IndexRetrieval
    ) -> Optional[IndexSubIndex]:
        """
        Find the subsection index for a given main chunk.

        Args:
            main_chunk: The main chunk to find subsections for
            index: The index structure

        Returns:
            IndexSubIndex or None if not found
        """
        for sub_index in index.sub_index_elements:
            # Match by original index element
            if sub_index.index_element == main_chunk.original_index_element:
                return sub_index
        return None

    def _extract_headers_from_content(
        self,
        content: str
    ) -> List[Tuple[int, str]]:
        """
        Extract headers from a content string (not entire document).

        Args:
            content: The content to extract headers from

        Returns:
            List of tuples containing (line_number, header_text)
        """
        headers = []
        lines = content.split('\n')
        pattern = re.compile(r'^#\s+(.+)$')

        for line_num, line in enumerate(lines):
            match = pattern.match(line)
            if match:
                header_text = match.group(1).strip()
                headers.append((line_num, header_text))

        return headers

    def _create_sub_chunks(
        self,
        parent_chunk: DocumentChunk,
        matched_headers: Dict[str, Tuple[int, str]],
        all_headers: List[Tuple[int, str]]
    ) -> List[DocumentChunk]:
        """
        Create subsection chunks within a main chunk.

        Args:
            parent_chunk: The parent main chunk
            matched_headers: Dict mapping subsection index_element to (line_number, header_text)
            all_headers: All headers found in the parent chunk

        Returns:
            List of DocumentChunk objects for subsections
        """
        sub_chunks = []
        lines = parent_chunk.content.split('\n')

        # Sort matched headers by line number
        sorted_matches = sorted(
            matched_headers.items(),
            key=lambda x: x[1][0]
        )

        # Create subsection chunks
        for i, (index_element, (line_num, header_text)) in enumerate(sorted_matches):
            start_line = line_num

            # Determine end line (before next matched header or EOF)
            if i + 1 < len(sorted_matches):
                end_line = sorted_matches[i + 1][1][0] - 1
            else:
                end_line = len(lines) - 1

            # Extract content (including header line)
            content = '\n'.join(lines[start_line:end_line + 1]).strip()

            # Sanitize chunk name (compact version: "1.1_Section_Name")
            chunk_name = self._sanitize_chunk_name(index_element)

            # Calculate absolute line numbers
            absolute_start = parent_chunk.start_line + start_line
            absolute_end = parent_chunk.start_line + end_line

            sub_chunks.append(DocumentChunk(
                chunk_name=chunk_name,
                content=content,
                original_index_element=index_element,
                start_line=absolute_start,
                end_line=absolute_end,
                parent_chunk_name=parent_chunk.chunk_name,
                chunk_level=2
            ))

        return sub_chunks

    def _get_unmatched_subsections(
        self,
        chunks: List[DocumentChunk],
        index: IndexRetrieval
    ) -> List[str]:
        """
        Get list of subsection elements that weren't matched.

        Args:
            chunks: List of chunks with sub_chunks populated
            index: The index structure

        Returns:
            List of unmatched subsection element names
        """
        unmatched = []

        for sub_index in index.sub_index_elements:
            # Find corresponding main chunk
            main_chunk = None
            for chunk in chunks:
                if chunk.original_index_element == sub_index.index_element:
                    main_chunk = chunk
                    break

            if not main_chunk:
                continue

            # Check which subsections were matched
            matched_elements = {sc.original_index_element for sc in main_chunk.sub_chunks}

            for sub_element in sub_index.sub_index_elements:
                if sub_element not in matched_elements:
                    unmatched.append(sub_element)

        return unmatched

    def _build_metadata(
        self,
        chunks: List[DocumentChunk],
        unmatched_main: List[str],
        unmatched_sub: List[str]
    ) -> ChunkingMetadata:
        """
        Build metadata about the chunking process.

        Args:
            chunks: List of created chunks
            unmatched_main: List of main index elements that weren't matched
            unmatched_sub: List of subsection elements that weren't matched

        Returns:
            ChunkingMetadata object
        """
        warnings = []

        # Check for unmatched main elements
        if unmatched_main:
            warnings.append(
                f"Found {len(unmatched_main)} unmatched index element(s): "
                f"{', '.join(unmatched_main)}"
            )

        # Check for unmatched subsection elements
        if unmatched_sub:
            warnings.append(
                f"Found {len(unmatched_sub)} unmatched subsection element(s): "
                f"{', '.join(unmatched_sub)}"
            )

        # Check if intro exists
        has_intro = any(chunk.chunk_name == "0_Intro" for chunk in chunks)

        # Count chunks
        main_chunks = [c for c in chunks if c.chunk_level == 1]
        sub_chunks = []
        for chunk in chunks:
            sub_chunks.extend(chunk.sub_chunks)

        total_chunks = len(main_chunks) + len(sub_chunks)

        return ChunkingMetadata(
            total_chunks=total_chunks,
            total_main_chunks=len(main_chunks),
            total_sub_chunks=len(sub_chunks),
            unmatched_index_elements=unmatched_main,
            unmatched_subsection_elements=unmatched_sub,
            has_intro=has_intro,
            processing_warnings=warnings
        )



if __name__ == "__main__":

    from tools.llamaparse.documentParser.parser import DocumentParser
    from tools.indexgeneration.tool import IndexGenerationTool
    from tools.openai.responses.client import ResponsesClient
    from tools.models.models import ChunkMetadata
    

    # Load Markdown
    #parser = DocumentParser()
    #markdown = parser.parse("testData/EPC_BIORIG.pdf", parse_mode="parse_document_with_llm")

    # Read Markdown locally even if it doesn't exist
    with open("testData/EPC_BIORIG.md", "r") as f:
        markdown = f.read()

    # Index Generation
    tool = IndexGenerationTool()
    index = tool.generate_index("testData/EPC_BIORIG.pdf")
    print(index)

    # Chunk document
    chunking_tool = ChunkingTool()
    result = chunking_tool.chunk_document(markdown, index, include_subsections=True)

    # Intialize ResponsesClient 
    client = ResponsesClient()  #

    # Access hierarchical structure
    for main_chunk in result.chunks:
        print(f"Main: {main_chunk.chunk_name}, Start Line: {main_chunk.start_line}, End Line: {main_chunk.end_line}")
        response = client.generate(
        input=f"Summarize the following chunk in one sentence. Extract keywords that represent the main topics discussed. List any references to other parts of the document if mentioned and extract any dates or timeframes to a specific event that you can find: \n{main_chunk.content}",
        schema=ChunkMetadata
    )
        print(f"    Summary: {response.summary}\n Time References: {response.timereferences}\n Keywords: {response.keywords}\n References: {response.references}")
        print("=====================================")


    # Check metadata
    print(f"Main chunks: {result.metadata.total_main_chunks}")
    print(f"Sub chunks: {result.metadata.total_sub_chunks}")
    print(f"Total: {result.metadata.total_chunks}")
    print(f"Unmatched subsections: {result.metadata.unmatched_subsection_elements}")
