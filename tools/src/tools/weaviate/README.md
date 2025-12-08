# Weaviate Tools

Vector database tools for document storage, chunking, and semantic search with multi-tenant isolation.

## Architecture

Four modular classes for complete Weaviate operations:

- **WeaviateFoundation**: Connection and authentication
- **WeaviateCollection**: Schema and tenant management
- **WeaviateData**: CRUD operations
- **WeaviateSearch**: Vector, keyword, hybrid search, and RAG

## Environment Variables

```bash
WEAVIATE_URL=https://your-cluster.weaviate.network
WEAVIATE_API_KEY=your-api-key
# OR for password auth:
# WEAVIATE_USERNAME=your-username
# WEAVIATE_PASSWORD=your-password
```

## Quick Start

### 1. Setup Collection with Multi-Tenancy

```python
from tools.weaviate import WeaviateCollection
from weaviate.classes.config import DataType

collection = WeaviateCollection()
collection.connect()

# Create collection with multi-tenancy for client isolation
collection.ensure_collection(
    name="Documents",
    enable_multi_tenancy=True,
    description="Document chunks with embeddings",
    properties=[
        {"name": "chunk_text", "data_type": DataType.TEXT},
        {"name": "document_id", "data_type": DataType.TEXT, "skip_vectorization": True},
        {"name": "document_name", "data_type": DataType.TEXT, "skip_vectorization": True},
        {"name": "project_id", "data_type": DataType.TEXT, "skip_vectorization": True},
        {"name": "chunk_index", "data_type": DataType.INT, "skip_vectorization": True},
        {"name": "page_number", "data_type": DataType.INT, "skip_vectorization": True},
    ]
)

# Create tenant for each client
collection.ensure_tenant("Documents", "client_123")

collection.disconnect()
```

### 2. Insert Document Chunks

```python
from tools.weaviate import WeaviateData

data = WeaviateData()
data.connect()

# Prepare chunks with metadata
chunks = [
    {
        "properties": {
            "chunk_text": "This contract is effective as of January 1, 2024...",
            "document_id": "doc_001",
            "document_name": "contract_2024.pdf",
            "project_id": "proj_456",
            "chunk_index": 0,
            "page_number": 1
        }
    },
    {
        "properties": {
            "chunk_text": "Payment terms: Net 30 days from invoice date...",
            "document_id": "doc_001",
            "document_name": "contract_2024.pdf",
            "project_id": "proj_456",
            "chunk_index": 1,
            "page_number": 2
        }
    }
]

# Batch insert with tenant isolation
result = data.insert_many(
    collection_name="Documents",
    objects=chunks,
    tenant="client_123"
)

print(f"Inserted: {result['successful']}, Failed: {result['failed']}")

data.disconnect()
```

### 3. Search Documents

#### Vector Search (Semantic)

```python
from tools.weaviate import WeaviateSearch

search = WeaviateSearch()
search.connect()

results = search.vector_search(
    collection_name="Documents",
    query="payment terms and conditions",
    limit=5,
    tenant="client_123"
)

for obj in results:
    print(f"Distance: {obj['distance']}")
    print(f"Text: {obj['properties']['chunk_text']}")
    print(f"Document: {obj['properties']['document_name']}")
    print("---")
```

#### Keyword Search (BM25)

```python
results = search.keyword_search(
    collection_name="Documents",
    query="liability indemnification",
    limit=5,
    tenant="client_123"
)
```

#### Hybrid Search (Vector + Keyword)

```python
results = search.hybrid_search(
    collection_name="Documents",
    query="contract termination clause",
    alpha=0.7,  # 0=keyword only, 1=vector only, 0.5=balanced
    limit=5,
    tenant="client_123"
)
```

### 4. Filter by Project or Document

```python
# Create filters
project_filter = search.create_filter("project_id", "equal", "proj_456")
doc_filter = search.create_filter("document_id", "equal", "doc_001")

# Combine filters
combined = search.combine_filters([project_filter, doc_filter], "and")

# Search with filters
results = search.hybrid_search(
    collection_name="Documents",
    query="payment schedule",
    filters=combined,
    tenant="client_123"
)
```

### 5. RAG (Retrieval Augmented Generation)

```python
rag_result = search.rag_query(
    collection_name="Documents",
    query="liability and indemnification",
    prompt="Summarize the liability and indemnification terms from these contract sections:",
    search_type="hybrid",  # or "vector" or "keyword"
    alpha=0.7,
    limit=5,
    tenant="client_123"
)

print("Generated Summary:")
print(rag_result['generated_text'])

print("\nSource Chunks:")
for obj in rag_result['objects']:
    print(f"- {obj['properties']['document_name']} (page {obj['properties']['page_number']})")
```

## Complete Workflow Example

```python
from tools.weaviate import WeaviateCollection, WeaviateData, WeaviateSearch
from weaviate.classes.config import DataType

# 1. Setup
collection = WeaviateCollection()
with collection.connection_context():
    collection.ensure_collection(
        name="Documents",
        enable_multi_tenancy=True,
        properties=[
            {"name": "chunk_text", "data_type": DataType.TEXT},
            {"name": "document_id", "data_type": DataType.TEXT, "skip_vectorization": True},
            {"name": "project_id", "data_type": DataType.TEXT, "skip_vectorization": True}
        ]
    )
    collection.ensure_tenant("Documents", "client_123")

# 2. Insert data
data = WeaviateData()
with data.connection_context():
    chunks = [{"properties": {"chunk_text": "...", "document_id": "doc_001", "project_id": "proj_456"}}]
    result = data.insert_many("Documents", chunks, tenant="client_123")

# 3. Search
search = WeaviateSearch()
with search.connection_context():
    project_filter = search.create_filter("project_id", "equal", "proj_456")
    results = search.hybrid_search(
        collection_name="Documents",
        query="search query",
        filters=project_filter,
        tenant="client_123"
    )
```

## Key Features

### Multi-Tenancy
- Each client = one tenant
- Complete data isolation
- No cross-client data leakage

### Metadata Support
- Document tracking (ID, name)
- Project association
- Chunk positioning (index, page)
- Custom properties

### Search Options
- **Vector**: Semantic similarity using embeddings
- **Keyword**: Traditional BM25 text search
- **Hybrid**: Combines both with alpha weighting
- **RAG**: Generative AI with context retrieval

### Filtering
- Filter by client, project, document
- Combine multiple filters with AND/OR
- Full property-based filtering support

## Connection Patterns

All tools support three connection patterns. Context managers automatically handle connection lifecycle, ensuring proper cleanup even if errors occur.

### Manual

```python
tool = WeaviateCollection()
tool.connect()
# ... operations ...
tool.disconnect()
```
Use when you need explicit control over connection timing or want to reuse the connection across multiple operations.

### Context Manager

```python
tool = WeaviateCollection()
with tool.connection_context():
    # ... operations ...
    # Connection automatically closes when exiting the block
```
Recommended pattern. Guarantees proper cleanup and handles exceptions gracefully.

### Direct Context

```python
with WeaviateCollection() as client:
    # ... operations ...
    # Both initialization and cleanup are automatic
```
Most concise. Best for single-use operations where you don't need to reference the tool instance.

## Error Handling

All methods raise clear exceptions:
- `ValueError`: Invalid parameters or non-existent resources
- `ConnectionError`: Connection issues

```python
try:
    data.insert("Documents", properties, tenant="client_123")
except ValueError as e:
    print(f"Insert failed: {e}")
except ConnectionError as e:
    print(f"Connection error: {e}")
```

## Naming Conventions

- **Collections**: Start with uppercase (e.g., "Documents")
- **Properties**: Start with lowercase (e.g., "chunk_text")
- **Tenants**: Use client identifiers (e.g., "client_123")

## Data Isolation Strategy

```
Client A (tenant: client_a)
  ├── Project 1 (filter: project_id=proj_1)
  │   ├── Document 1 (filter: document_id=doc_1)
  │   └── Document 2
  └── Project 2
      └── Document 3

Client B (tenant: client_b)
  └── Project 1 (filter: project_id=proj_1)
      └── Document 1
```

Multi-tenancy ensures clients never see each other's data. Filters separate projects and documents within a tenant.
