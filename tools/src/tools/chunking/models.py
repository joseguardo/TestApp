"""Data models for document chunking."""
from __future__ import annotations
from pydantic import BaseModel, Field
from typing import List, Optional


class DocumentChunk(BaseModel):
    """
    Represents a single chunk of a document.

    Attributes:
        chunk_name: Sanitized chunk name (e.g., "0_Intro", "1.1_Section_Name")
        content: The actual text content of the chunk (stripped of leading/trailing whitespace)
        original_index_element: Original index element text for traceability
        start_line: Line number where chunk starts (0-indexed)
        end_line: Line number where chunk ends (0-indexed)
        parent_chunk_name: Name of parent chunk (for subsections)
        chunk_level: Hierarchical level (1 for main, 2 for subsection)
        sub_chunks: List of nested subsection chunks
    """
    chunk_name: str = Field(..., description="Sanitized chunk name with underscores")
    content: str = Field(..., description="Text content of the chunk")
    original_index_element: Optional[str] = Field(None, description="Original index element for traceability")
    start_line: int = Field(..., description="Starting line number (0-indexed)")
    end_line: int = Field(..., description="Ending line number (0-indexed)")
    parent_chunk_name: Optional[str] = Field(None, description="Parent chunk name for subsections")
    chunk_level: int = Field(1, description="Hierarchical level: 1 for main, 2 for subsection")
    sub_chunks: List[DocumentChunk] = Field(default_factory=list, description="Nested subsection chunks")


class ChunkingMetadata(BaseModel):
    """
    Metadata about the chunking process.

    Attributes:
        total_chunks: Total number of chunks created (including all levels)
        total_main_chunks: Number of main level chunks
        total_sub_chunks: Number of subsection chunks
        unmatched_index_elements: Index elements that couldn't be matched to headers
        unmatched_subsection_elements: Subsection elements that couldn't be matched
        has_intro: Whether an intro chunk (0_Intro) was created
        processing_warnings: List of warnings generated during processing
    """
    total_chunks: int = Field(..., description="Total number of chunks created (all levels)")
    total_main_chunks: int = Field(0, description="Number of main level chunks")
    total_sub_chunks: int = Field(0, description="Number of subsection chunks")
    unmatched_index_elements: List[str] = Field(default_factory=list, description="Index elements with no header match")
    unmatched_subsection_elements: List[str] = Field(default_factory=list, description="Subsection elements with no header match")
    has_intro: bool = Field(False, description="Whether intro chunk exists")
    processing_warnings: List[str] = Field(default_factory=list, description="Warnings during processing")


class ChunkingResult(BaseModel):
    """
    Result of document chunking operation.

    Attributes:
        chunks: List of document chunks
        metadata: Metadata about the chunking process
    """
    chunks: List[DocumentChunk] = Field(..., description="List of document chunks")
    metadata: ChunkingMetadata = Field(..., description="Chunking process metadata")
