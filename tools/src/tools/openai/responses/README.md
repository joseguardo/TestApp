# Responses API

The Responses API provides powerful text generation capabilities with support for structured outputs, streaming, file inputs, and background processing.

## Overview

The Responses API is designed for generating AI responses with flexible control over:
- Output format (text or structured)
- Processing mode (synchronous, streaming, or background)
- Input types (text or files)
- Reasoning effort levels

---

## Available Models

- **gpt-5** - Latest flagship model
- **gpt-5-mini** - Smaller, faster variant
- **gpt-5-nano** - Lightweight version
- **gpt-4.1-mini** - Previous generation mini
- **gpt-4.1-nano** - Previous generation nano

---

## Core Capabilities

### 1. Simple Text Generation

Generate text responses with customizable roles and reasoning effort.

```python
from openai import OpenAI

client = OpenAI()

response = client.responses.create(
    model="gpt-5",
    reasoning={"effort": "low"},
    input=[
        {
            "role": "developer",
            "content": "Talk like a pirate."
        },
        {
            "role": "user",
            "content": "Are semicolons optional in JavaScript?"
        }
    ]
)

print(response.output_text)
```

**Key Features:**
- Custom roles (developer, user, system)
- Reasoning effort control (low, medium, high)
- Simple text output

---

### 2. Structured Output

Define deterministic output structures to avoid parsing LLM outputs.

**Why Use Structured Outputs:**
- **Type-safe**: Reliable data validation
- **Explicit refusals**: Clear when model can't answer
- **Simpler prompting**: No need to explain format in prompt
- **Deterministic**: Guaranteed output structure

**Supported Since:** gpt-4o (2024-08-06)

**Supported Types:**
- String, Number, Boolean, Integer
- Object, Array, Enum, anyOf

**String Properties:**
- `pattern`: Regular expression validation
- `format`: Predefined formats (date-time, time, date, duration, email, hostname, ipv4, ipv6, uuid)

**Number Properties:**
- `multipleOf`, `maximum`, `exclusiveMaximum`, `minimum`, `exclusiveMinimum`

**Array Properties:**
- `minItems`, `maxItems`

#### Basic Structured Output Example

```python
from openai import OpenAI
from pydantic import BaseModel, Field

client = OpenAI()

class CalendarEvent(BaseModel):
    name: str = Field(..., description="Name of the event")
    date: str
    participants: list[str] = Field(..., description="Names of attendees")

response = client.responses.parse(
    model="gpt-4o-2024-08-06",
    input=[
        {"role": "system", "content": "Extract the event information."},
        {
            "role": "user",
            "content": "Alice and Bob are going to a science fair on Friday.",
        },
    ],
    text_format=CalendarEvent,
)

event = response.output_parsed
print(f"Event: {event.name}")
print(f"Date: {event.date}")
print(f"Participants: {', '.join(event.participants)}")
```

#### Chain of Thought with Structured Output

Combine reasoning steps with structured outputs.

```python
from openai import OpenAI
from pydantic import BaseModel

client = OpenAI()

class Step(BaseModel):
    explanation: str
    output: str

class MathReasoning(BaseModel):
    steps: list[Step]
    final_answer: str

response = client.responses.parse(
    model="gpt-4o-2024-08-06",
    input=[
        {
            "role": "system",
            "content": "You are a helpful math tutor. Guide the user through the solution step by step.",
        },
        {"role": "user", "content": "How can I solve 8x + 7 = -23"},
    ],
    text_format=MathReasoning,
)

math_reasoning = response.output_parsed

# Access structured reasoning
for i, step in enumerate(math_reasoning.steps, 1):
    print(f"Step {i}: {step.explanation}")
    print(f"Output: {step.output}\n")

print(f"Final Answer: {math_reasoning.final_answer}")
```

---

### 3. Background Mode

Execute long-running tasks without timeouts or connectivity issues.

**When to Use:**
- Complex reasoning problems (minutes to hours)
- Large document processing
- Extensive data analysis

**Workflow Stages:**
1. **Launch**: Start background task
2. **Poll**: Check status periodically
3. **Retrieve**: Get results when complete
4. **Cancel**: Stop if needed

#### Launch Background Task

```python
from openai import OpenAI

client = OpenAI()

response = client.responses.create(
    model="o3",
    input="Write a very long novel about otters in space.",
    background=True,
)

print(f"Status: {response.status}")
print(f"ID: {response.id}")
```

#### Poll for Completion

```python
from openai import OpenAI
from time import sleep

client = OpenAI()

# Start background task
response = client.responses.create(
    model="o3",
    input="Write a very long novel about otters in space.",
    background=True,
)

# Poll until complete
while response.status in {"queued", "in_progress"}:
    print(f"Current status: {response.status}")
    sleep(2)
    response = client.responses.retrieve(response.id)

print(f"Final status: {response.status}")
if response.status == "completed":
    print(f"Output:\n{response.output_text}")
```

#### Cancel Background Task

```python
from openai import OpenAI

client = OpenAI()

# Cancel by ID
response = client.responses.cancel("resp_123")
print(f"Status: {response.status}")
```

---

### 4. Streaming

Receive responses incrementally as they're generated.

**Benefits:**
- Lower perceived latency
- Better user experience
- Real-time feedback

**Key Events:**
- `response.created` - Response initiated
- `response.output_text.delta` - Text chunk received
- `response.completed` - Response finished
- `error` - Error occurred

#### Stream Text Response

```python
from openai import OpenAI

client = OpenAI()

stream = client.responses.create(
    model="gpt-5",
    input=[
        {
            "role": "user",
            "content": "Say 'double bubble bath' ten times fast.",
        },
    ],
    stream=True,
)

for event in stream:
    if event.type == "response.output_text.delta":
        print(event.delta, end="", flush=True)
    elif event.type == "response.completed":
        print("\n\nCompleted!")
```

#### Stream Structured Output

```python
from typing import List
from openai import OpenAI
from pydantic import BaseModel

class EntitiesModel(BaseModel):
    attributes: List[str]
    colors: List[str]
    animals: List[str]

client = OpenAI()

with client.responses.stream(
    model="gpt-4.1",
    input=[
        {"role": "system", "content": "Extract entities from the input text"},
        {
            "role": "user",
            "content": "The quick brown fox jumps over the lazy dog with piercing blue eyes",
        },
    ],
    text_format=EntitiesModel,
) as stream:
    for event in stream:
        if event.type == "response.refusal.delta":
            print(f"Refusal: {event.delta}", end="")
        elif event.type == "response.output_text.delta":
            print(event.delta, end="")
        elif event.type == "response.error":
            print(f"Error: {event.error}")
        elif event.type == "response.completed":
            print("\n\nCompleted!")

    # Get final parsed structure
    final_response = stream.get_final_response()
    entities = final_response.output_parsed

    print(f"\nAttributes: {entities.attributes}")
    print(f"Colors: {entities.colors}")
    print(f"Animals: {entities.animals}")
```

---

### 5. File Inputs

Process PDF files with vision capabilities (text + images).

**Features:**
- Extract text and images from PDFs
- Multi-modal understanding
- Up to 50MB file size

**Recommended Models:**
- `gpt-4o-mini` - Cost-effective for file processing
- `gpt-4.1-mini` - Balanced performance

#### File URL Input

Provide external URLs directly:

```python
from openai import OpenAI

client = OpenAI()

response = client.responses.create(
    model="gpt-5",
    input=[
        {
            "role": "user",
            "content": [
                {
                    "type": "input_text",
                    "text": "Analyze the letter and provide a summary of key points.",
                },
                {
                    "type": "input_file",
                    "file_url": "https://example.com/document.pdf",
                },
            ],
        },
    ]
)

print(response.output_text)
```

#### Upload and Use Files

Upload files first, then reference by ID:

```python
from openai import OpenAI

client = OpenAI()

# Upload file
file = client.files.create(
    file=open("document.pdf", "rb"),
    purpose="user_data"
)

# Use uploaded file
response = client.responses.create(
    model="gpt-5",
    input=[
        {
            "role": "user",
            "content": [
                {
                    "type": "input_file",
                    "file_id": file.id,
                },
                {
                    "type": "input_text",
                    "text": "What are the main topics covered in this document?",
                },
            ]
        }
    ]
)

print(response.output_text)
```

---

## Best Practices

### 1. Choose the Right Model

- **gpt-5**: Complex reasoning, high accuracy
- **gpt-5-mini**: Balanced performance and cost
- **gpt-5-nano**: Fast, simple tasks
- **gpt-4.1-mini/nano**: Legacy support

### 2. Use Structured Outputs When Possible

- More reliable than parsing text
- Better error handling
- Type-safe integration

### 3. Optimize for Your Use Case

- **Real-time interactions**: Use streaming
- **Long tasks**: Use background mode
- **Data extraction**: Use structured outputs
- **File analysis**: Use file inputs with gpt-4o-mini

### 4. Handle Errors Gracefully

```python
from openai import OpenAI

client = OpenAI()

try:
    response = client.responses.create(
        model="gpt-5",
        input=[{"role": "user", "content": "Hello"}]
    )
    print(response.output_text)
except Exception as e:
    print(f"Error: {e}")
```

### 5. Set Appropriate Reasoning Effort

- `low`: Fast, simple questions
- `medium`: Standard reasoning
- `high`: Complex problem-solving

---

## Common Patterns

### Pattern 1: Simple Q&A

```python
response = client.responses.create(
    model="gpt-5-mini",
    input=[{"role": "user", "content": question}]
)
answer = response.output_text
```

### Pattern 2: Data Extraction

```python
response = client.responses.parse(
    model="gpt-4o-2024-08-06",
    input=[
        {"role": "system", "content": "Extract data from text"},
        {"role": "user", "content": user_input}
    ],
    text_format=YourPydanticModel
)
data = response.output_parsed
```

### Pattern 3: File Analysis

```python
file = client.files.create(file=open("doc.pdf", "rb"), purpose="user_data")
response = client.responses.create(
    model="gpt-4o-mini",
    input=[{
        "role": "user",
        "content": [
            {"type": "input_file", "file_id": file.id},
            {"type": "input_text", "text": "Summarize this document"}
        ]
    }]
)
summary = response.output_text
```

---

## Integration Guidelines

When building plug-and-play tools:

1. **Abstract the client**: Create reusable wrapper
2. **Default to sensible values**: Model, reasoning effort
3. **Support both sync and async**: Flexibility
4. **Handle streaming elegantly**: Optional callbacks
5. **Validate inputs**: Especially for structured outputs
6. **Provide clear error messages**: Help debugging

---

## Next Steps

These patterns will guide the creation of:
- **ResponsesClient**: Unified interface for all response types
- **StructuredResponsesClient**: Specialized for typed outputs
- **StreamingResponsesClient**: Real-time response handling
- **FileResponsesClient**: Document processing wrapper

Each tool will inherit from `Tool` base class and follow plug-and-play architecture.
