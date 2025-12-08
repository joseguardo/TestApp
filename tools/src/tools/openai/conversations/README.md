# Conversations API

The Conversations API manages conversation state across Response API calls, enabling multi-turn interactions with persistent context.

## Overview

Conversations provide a structured way to:
- Store conversation history
- Manage context across multiple API calls
- Track metadata and conversation state
- Handle MCP (Model Context Protocol) integrations
- Maintain multi-turn dialogue context

---

## Core Concepts

### Conversation Structure

A conversation consists of:
- **Conversation ID**: Unique identifier
- **Items**: Messages, tool calls, approvals
- **Metadata**: Custom key-value pairs (16 max)
- **State**: Active conversation context

### Item Types

1. **Message**: User/system messages
2. **MCP List Tools**: Available tools from MCP server
3. **MCP Approval Request**: Human approval requests
4. **MCP Approval Response**: Approval decisions
5. **MCP Tool Call**: Tool execution records

---

## Operations

### 1. Create Conversation

Initialize a new conversation with optional starting items and metadata.

```python
from openai import OpenAI

client = OpenAI()

conversation = client.conversations.create(
    metadata={"topic": "demo", "user_id": "user_123"},
    items=[
        {"type": "message", "role": "user", "content": "Hello!"}
    ]
)

print(f"Conversation ID: {conversation.id}")
print(f"Metadata: {conversation.metadata}")
```

**Parameters:**
- **items** (optional): Initial items (up to 20 at once)
- **metadata** (optional): Key-value pairs for organization

**Metadata Constraints:**
- Maximum 16 pairs
- Keys: max 64 characters
- Values: max 512 characters
- Useful for querying via API or dashboard

---

### 2. Retrieve Conversation

Get conversation details by ID.

```python
from openai import OpenAI

client = OpenAI()

conversation = client.conversations.retrieve("conv_123")

print(f"ID: {conversation.id}")
print(f"Created: {conversation.created_at}")
print(f"Metadata: {conversation.metadata}")
```

**Use Cases:**
- Check conversation status
- Retrieve metadata
- Verify conversation exists

---

### 3. List Items

Retrieve items (messages, tool calls) from a conversation.

```python
from openai import OpenAI

client = OpenAI()

items = client.conversations.items.list(
    "conv_123",
    limit=10
)

for item in items.data:
    if item.type == "message":
        print(f"{item.role}: {item.content}")
```

**Parameters:**
- **conversation_id** (required): The conversation to query
- **limit** (optional): Number of items to retrieve
- **include** (optional): Additional data to include

**Include Options:**

Available expansion options:
- `message.input_image.image_url` - Image URLs in messages
- `message.output_text.logprobs` - Token probabilities
- `web_search_call.action.sources` - Web search sources
- `code_interpreter_call.outputs` - Code execution outputs
- `computer_call_output.output.image_url` - Computer tool images
- `file_search_call.results` - File search results
- `reasoning.encrypted_content` - Encrypted reasoning tokens

**Example with Include:**

```python
items = client.conversations.items.list(
    "conv_123",
    include=["message.output_text.logprobs"],
    limit=5
)

for item in items.data:
    if hasattr(item, 'logprobs'):
        print(f"Token probabilities: {item.logprobs}")
```

---

### 4. Create Item

Add new items to an existing conversation.

```python
from openai import OpenAI

client = OpenAI()

items = client.conversations.items.create(
    "conv_123",
    items=[
        {
            "type": "message",
            "role": "user",
            "content": [{"type": "input_text", "text": "Hello!"}],
        },
        {
            "type": "message",
            "role": "user",
            "content": [{"type": "input_text", "text": "How are you?"}],
        }
    ],
)

print(f"Added {len(items.data)} items")
for item in items.data:
    print(f"- {item.id}")
```

**Parameters:**
- **conversation_id** (required): Target conversation
- **items** (required): List of items to add (up to 20)

**Item Types:**

#### Message Item

```python
{
    "type": "message",
    "role": "user",  # or "system"
    "content": "Message text"
}
```

Or with rich content:

```python
{
    "type": "message",
    "role": "user",
    "content": [
        {"type": "input_text", "text": "Analyze this image"},
        {"type": "input_image", "image_url": "https://..."}
    ]
}
```

---

### 5. Retrieve Item

Get a single item from a conversation.

```python
from openai import OpenAI

client = OpenAI()

item = client.conversations.items.retrieve("conv_123", "msg_abc")

print(f"Type: {item.type}")
print(f"Role: {item.role}")
print(f"Content: {item.content}")
```

**Parameters:**
- **conversation_id** (required): The conversation
- **item_id** (required): The item to retrieve

**Special Accessor:**

Use `last_id` to get the most recent item:

```python
# Get last item in conversation
last_item = client.conversations.items.retrieve("conv_123", "last_id")
print(f"Last message: {last_item.content}")
```

---

### 6. Delete Item

Remove an item from a conversation.

```python
from openai import OpenAI

client = OpenAI()

result = client.conversations.items.delete("conv_123", "msg_abc")

print(f"Deleted: {result.deleted}")
print(f"ID: {result.id}")
```

**Parameters:**
- **conversation_id** (required): The conversation
- **item_id** (required): The item to delete

**Use Cases:**
- Remove incorrect messages
- Clean up conversation history
- Manage context window size

---

## MCP (Model Context Protocol) Integration

### MCP Item Types

#### 1. MCP List Tools

Available tools from an MCP server.

```python
{
    "type": "mcp_list_tools",
    "id": "mcp_list_123",
    "server_label": "calculator_server",
    "tools": [
        {"name": "add", "description": "Add two numbers"},
        {"name": "multiply", "description": "Multiply numbers"}
    ],
    "error": None  # Optional error message
}
```

**Fields:**
- **id**: Unique identifier
- **server_label**: MCP server label
- **tools**: Available tool definitions
- **error** (optional): Error if listing failed

---

#### 2. MCP Approval Request

Request human approval for tool invocation.

```python
{
    "type": "mcp_approval_request",
    "id": "approval_123",
    "server_label": "file_server",
    "name": "delete_file",
    "arguments": '{"path": "/important/file.txt"}'
}
```

**Fields:**
- **id**: Unique approval request ID
- **server_label**: MCP server making request
- **name**: Tool name requiring approval
- **arguments**: JSON string of tool arguments

---

#### 3. MCP Approval Response

Human response to approval request.

```python
{
    "type": "mcp_approval_response",
    "approval_request_id": "approval_123",
    "approved": False  # or True
}
```

**Fields:**
- **approval_request_id**: References the request
- **approved**: Boolean approval decision

---

#### 4. MCP Tool Call

Record of tool execution.

```python
{
    "type": "mcp_tool_call",
    "id": "call_123",
    "server_label": "calculator_server",
    "name": "add",
    "arguments": '{"a": 5, "b": 3}',
    "output": "8",
    "status": "completed"  # or in_progress, incomplete, calling, failed
}
```

**Fields:**
- **id**: Unique tool call ID
- **server_label**: MCP server executing tool
- **name**: Tool name
- **arguments**: JSON string of arguments
- **output**: Tool execution result
- **status**: Execution state

**Status Values:**
- `in_progress` - Currently executing
- `completed` - Successfully finished
- `incomplete` - Partial completion
- `calling` - Invocation in progress
- `failed` - Execution failed

---

## Common Patterns

### Pattern 1: Simple Chat History

```python
from openai import OpenAI

client = OpenAI()

# Create conversation
conv = client.conversations.create()

# Add user message
client.conversations.items.create(
    conv.id,
    items=[{"type": "message", "role": "user", "content": "Hello"}]
)

# Generate response
response = client.responses.create(
    model="gpt-5",
    conversation_id=conv.id
)

# Add assistant response to history
client.conversations.items.create(
    conv.id,
    items=[{"type": "message", "role": "assistant", "content": response.output_text}]
)
```

---

### Pattern 2: Multi-Turn Dialogue

```python
from openai import OpenAI

client = OpenAI()

def chat(conversation_id, user_message):
    """Add message and get response."""
    # Add user message
    client.conversations.items.create(
        conversation_id,
        items=[{"type": "message", "role": "user", "content": user_message}]
    )

    # Generate response
    response = client.responses.create(
        model="gpt-5",
        conversation_id=conversation_id
    )

    # Add to conversation
    client.conversations.items.create(
        conversation_id,
        items=[{"type": "message", "role": "assistant", "content": response.output_text}]
    )

    return response.output_text

# Usage
conv = client.conversations.create()
reply1 = chat(conv.id, "What is Python?")
reply2 = chat(conv.id, "How do I install it?")  # Maintains context
```

---

### Pattern 3: Conversation with Metadata

```python
from openai import OpenAI

client = OpenAI()

# Create with metadata
conv = client.conversations.create(
    metadata={
        "user_id": "user_123",
        "session_id": "session_456",
        "topic": "technical_support",
        "priority": "high"
    }
)

# Query by metadata (via dashboard or API)
# conversations = client.conversations.list(metadata={"user_id": "user_123"})
```

---

### Pattern 4: Context Window Management

```python
from openai import OpenAI

client = OpenAI()

# Get conversation items
items = client.conversations.items.list("conv_123", limit=100)

# Keep only last N messages
MAX_MESSAGES = 20
if len(items.data) > MAX_MESSAGES:
    # Delete oldest messages
    for item in items.data[:-MAX_MESSAGES]:
        client.conversations.items.delete("conv_123", item.id)
```

---

## Best Practices

### 1. Use Metadata Effectively

```python
# Good: Structured metadata
metadata = {
    "user_id": "user_123",
    "session_start": "2024-11-09T10:00:00Z",
    "language": "en",
    "context": "customer_support"
}

# Bad: Unstructured or redundant
metadata = {
    "random_info": "some long text...",
    "duplicate_id": "user_123"
}
```

---

### 2. Manage Context Size

- Monitor conversation length
- Delete old messages when not needed
- Use `limit` parameter to fetch recent items only
- Consider conversation chunking for very long dialogues

---

### 3. Handle Errors Gracefully

```python
from openai import OpenAI

client = OpenAI()

try:
    conversation = client.conversations.retrieve("conv_123")
except Exception as e:
    print(f"Conversation not found: {e}")
    # Create new conversation or handle error
```

---

### 4. Structure Item Creation

```python
# Good: Batch related items
items = [
    {"type": "message", "role": "system", "content": "You are helpful"},
    {"type": "message", "role": "user", "content": "Hello"}
]
client.conversations.items.create(conv_id, items=items)

# Less efficient: Multiple API calls
client.conversations.items.create(conv_id, items=[item1])
client.conversations.items.create(conv_id, items=[item2])
```

---

### 5. Use Include Wisely

Only request additional data when needed:

```python
# Only when you need logprobs
items = client.conversations.items.list(
    conv_id,
    include=["message.output_text.logprobs"]
)

# Default for normal usage
items = client.conversations.items.list(conv_id)
```

---

## Integration Guidelines

When building plug-and-play tools:

1. **Abstract conversation management**: Hide complexity
2. **Automatic context tracking**: Store messages seamlessly
3. **Metadata helpers**: Easy tagging and organization
4. **Context window management**: Auto-cleanup strategies
5. **Error recovery**: Handle missing/deleted conversations
6. **MCP integration**: Support tool calling workflows

---

## Next Steps

These patterns will guide the creation of:
- **ConversationManager**: Full conversation lifecycle management
- **ChatSession**: Simple chat interface with history
- **ContextManager**: Smart context window handling
- **MCPIntegration**: Tool calling and approval workflows

Each tool will inherit from `Tool` base class and follow plug-and-play architecture.
