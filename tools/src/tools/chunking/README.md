# Chunking Strategy

It is useful to chunk the documents into smaller pieces to be able to extract knowledge in a much preciser way. 

## 1. Chunking based on index with document parsed with llm 

Workflow: 

1. The document is parsed to markdown using DocumentParser from our tool Llamaparse. 
2. The index is extracted using IndexGenerationTool from our tool indexgeneration. 
3. All of the lines started by # from our parsed document are extracted. 
4. We map the elements from our index to the lines started by #. 
5. Once that structure is generated we divide the document into the different parts. 

Output: 
Chunks that represent the exact document structure based on the index


### Code Snippets: 

- Index BaseModel
class IndexSubIndex(BaseModel):
    index_element: str=Field(..., description="The main index element")
    sub_index_elements: List[str]=Field(..., description="List of sub-index elements under the main index element")

class IndexRetrieval(BaseModel):
    index_elements: List[str]=Field(..., description="List of main index elements")
    sub_index_elements: List[IndexSubIndex]=Field(..., description="List of sub-index elements grouped by main index elements")

- Index Extraction
tool = IndexGenerationTool()
index = tool.generate_index("infoMemo.pdf")

- Parser
parser = DocumentParser(language=language)
markdown = parser.parse(file_path, parse_mode="parse_document_with_llm")



### Your task: 
Focus only on building a tool that takes both, the parsed markdown and the index as arguments and outputs the chunks. 
Take into account that the content until the first index element can't be lost and needs to be stored as 0_Intro. 
The name of each chunk must be the name of each section but substituting whitespaces " " for "_". 
This tool must inherit from Tool inside of base.py and the design pattern must be as minimalistic and robust as possible. 



