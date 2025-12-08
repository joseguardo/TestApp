from pydantic import BaseModel, Field
from typing import List 

class IndexSubIndex(BaseModel):
    index_element: str=Field(..., description="The main index element")
    sub_index_elements: List[str]=Field(..., description="List of sub-index elements under the main index element")

class IndexRetrieval(BaseModel):
    index_elements: List[str]=Field(..., description="List of main index elements")
    sub_index_elements: List[IndexSubIndex]=Field(..., description="List of sub-index elements grouped by main index elements")

class ChunkMetadata(BaseModel):
    summary: str=Field(..., description="A brief summary of the chunk content")
    keywords: List[str]=Field(..., description="List of keywords relevant to the chunk content")
    references: List[str]=Field(..., description="List of references to other parts of the document.")
    timereferences: List[str]=Field(..., description="List of time-based references mentioned in the chunk content either as specific dates, durations, timeframes or intervals with respect to a certain event.")