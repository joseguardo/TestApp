# Index Generation

## Pipeline
The goal of this tool is to generate an index based on a file input. 
The pipeline must be as minimalistic as possible and follow the next steps: 
0. First 7 pages of the file are taken and converted into processing file. 
1. Processing file is Uploaded to OpenAI (Use: ResponsesClient inside of openai, function agenerate_with_file)
2. The prompt used must be taken from prompts inside of openai (from TaskPrompts use IndexGeneration)
3. Structured ouput must be used (Use: from models.py inside of models use IndexRetrieval)


## Design Pattern
Inherit from Tool inside of base.py to easen the production and also centralize loading of api-keys. 
Proceed to be as minimalistic and robust as possible. 

