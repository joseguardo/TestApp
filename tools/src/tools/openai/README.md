# OpenAI 

All of the modules in this directory provide integration with OpenAI's API.
They are designed to be used as plug -and-play components within a larger system.


## Structure of the module

Our OpenAI modules will be part of a NitidoOpenAI class. 
This class will inherit as any other tool class from Tool inside of base.py. 
The goal is to build modules that allow to choose simply if a structured output wants to be used or not by passing a pydantic BaseModel, which system and user prompts will be used, if completions, responses, file input, etc., and which model will be used out the ones that are available are used. 

*Available models:* gpt-5, gpt-5-mini, gpt-5-nano, gpt-4.1-mini, gpt-4.1-nano


## RESPONSES API
### Simple Text Generation: 
*Specs:* 
If specified, reasoning and different roles cand be given personalized for each call. 
```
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



### Structured Output: Our goal is to deterministically define the output structure to avoid having to parse LLM outputs. 

*Specs:* 
- Pydantic Basemodel, Field are used. 
- Reliable type-safety
- Explicit refusals
- Simpler Prompting
- Structure ouputs is available starting from gpt4o 
- Supported types: String, Number, Boolean, Integer, Object, Array, Enum, anyOf
- Supported strin properties: pattern (regular expression that the string must match), format (predefined formats for strings: date-time, time, date, duration, email, hostnmae, ipv4, ipv6, uuid), number (supported types: multipleOf, maximum, exclusiveMaximum, inimnum, exclusiveMinimum) array (minItems, maxItems)

```
from openai import OpenAI
from pydantic import BaseModel

client = OpenAI()

class CalendarEvent(BaseModel):
    name: str=Field(..., description="name of the event")
    date: str
    participants: list[str]=Field(..., description="Names of the members that will be attending the event")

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
```


#### Chain of Thought as concatenation of structured outputs

```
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
        {"role": "user", "content": "how can I solve 8x + 7 = -23"},
    ],
    text_format=MathReasoning,
)

math_reasoning = response.output_parsed
```

### Background Mode: Since reasoning models can take several minutes to solve complex problems enabling background mode allows you to execute long-running tasks without having to worry about timeouts or other connectivity issues


*Specs:* 
- It is divided into three stages: launching - polling - cancelling

from openai import OpenAI

client = OpenAI()

resp = client.responses.create(
  model="o3",
  input="Write a very long novel about otters in space.",
  background=True,
)

print(resp.status)

from openai import OpenAI
from time import sleep

client = OpenAI()

resp = client.responses.create(
  model="o3",
  input="Write a very long novel about otters in space.",
  background=True,
)

while resp.status in {"queued", "in_progress"}:
  print(f"Current status: {resp.status}")
  sleep(2)
  resp = client.responses.retrieve(resp.id)

print(f"Final status: {resp.status}\nOutput:\n{resp.output_text}")

from openai import OpenAI
client = OpenAI()

resp = client.responses.cancel("resp_123")

print(resp.status)



### Streaming API responses

*Specs:* 
- The responses Api uses semantic searches for streaming.
- Each event is typed with a predefined schema so you can listen for events you care about. 
- The most common events that are listened to are: 
- `response.created`
- `response.output_text.delta`
- `response.completed`
- `error`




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
    print(event)

#### Streaming Structured Output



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
            print(event.delta, end="")
        elif event.type == "response.output_text.delta":
            print(event.delta, end="")
        elif event.type == "response.error":
            print(event.error, end="")
        elif event.type == "response.completed":
            print("Completed")
            # print(event.response.output)

    final_response = stream.get_final_response()
    print(final_response)


### File inputs: can accept pdf files to enable vision capabilities. 
*Specs:* 
- Context is built by adding extracted text and image of each page
- This way the model can use both to generate the response. 
- Maximal 50MB
- Preferably use gpt-4o-mini or gpt-4.1-mini for this task


File URLs: Uploading files by linking external URLS
```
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
                    "text": "Analyze the letter and provide a summary of the key points.",
                },
                {
                    "type": "input_file",
                    "file_url": "https://www.berkshirehathaway.com/letters/2024ltr.pdf",
                },
            ],
        },
    ]
)

print(response.output_text)
```

Uploading Files: 
from openai import OpenAI
client = OpenAI()

file = client.files.create(
    file=open("draconomicon.pdf", "rb"),
    purpose="user_data"
)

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
                    "text": "What is the first dragon in the book?",
                },
            ]
        }
    ]
)

print(response.output_text)



## CONVERSATIONS API
Create and manage conversation to store and retrieve conversation state across Response API calls. 

#### Create Conversation

*Specs:* 
- Items: Initial items to include in the conversation context. You may add up to 20 items at a time.
    - Message: initial context messages
        - content: message itself
        - role: system or user
        - type: always *message*
    - MCP list tools: A list of tools available on an MCP server.
        - id: unique id of the list
        - server_label: the label of the MCP server
        - tools: the available tools on the server
        - type of the item: always *mcp_list_tools*
        - optional error: error message if the server could not list tools. 

    - MCP approval request: a human approval of a tool invocation
        - arguments: a string of arguments for the tool
        - id: the unique id of the approval request
        - name: the name of the tool to run
        - server_label: the label of the MCP server making the request
        - type: always: *mcp_approval_request*

    - MCP approval response: a response to an MCP approval request
        - approval_request_id: the id of the approval request
        - approve: boolean whether the reques was approved or not
        - type: the type of the item: always *mcp_approval_response*

    - MCP tool call: 
        - arguments: a json string of the arguments passed to the tool
        - id: the unique ID of the tool
        - name: the name of the tool that was run
        - server_label: the label of the MCP server running the tool
        - type: always *mcp_call*
        - output: the output from the tool call
        - status: status of the tool call: in_progress, completed, incomplete, calling or failed

- Metadata: Set of 16 key-value pairs that can be attached to an object. This can be useful for storing additional information about the object in a structured format, and querying for objects via API or the dashboard. Keys are strings with a maximum length of 64 characters. Values are strings with a maximum length of 512 characters.
```
from openai import OpenAI
client = OpenAI()

conversation = client.conversations.create(
  metadata={"topic": "demo"},
  items=[
    {"type": "message", "role": "user", "content": "Hello!"}
  ]
)
print(conversation)
```

#### Retrieve a conversation
Is used to get a conversation. 

*Specs:* 
- Requires only conversation_id

from openai import OpenAI
client = OpenAI()

conversation = client.conversations.retrieve("conv_123")
print(conversation)

#### List Items
Is used to get the content of the conversation: 
*Specs:* 
- conversation_id: the id of the conversation to list the items for
- include: Specify additional output data to include in the model response. Currently supported values are:
    -  message.input_image.image_url
        -  message.output_text.logprobs: Include logprobs with assistant messages.
        -  web_search_call.action.sources: Include the sources of the web search tool call.
        -  code_interpreter_call.outputs: Include outputs of Python code execution in code interpreter tool call items.
        -  computer_call_output.output.image_url: Include image URLs from the computer call output.
        -  file_search_call.results: Include search results of the file search tool call.
        -  reasoning.encrypted_content: Include an encrypted version of reasoning tokens in reasoning item outputs (for multi-turn/stateless Responses API usage).

- limit: number of items to retrieve

from openai import OpenAI
client = OpenAI()

items = client.conversations.items.list("conv_123", limit=10)
print(items.data)

#### Create Item
Is used to add new items to an existing conversation.

*Specs:* 
- conversation_id
- items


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
print(items.data)

#### Retrieve an Item 
Get a single item from a conversation with given IDs

*Specs:* 
- conversation_id: the id of the conversation that contains the item
- item_id: the id of the item to retrieve
- items has a object called last_id that allows you to retrieve/manipulate the last item of the conversation

from openai import OpenAI
client = OpenAI()

item = client.conversations.items.retrieve("conv_123", "msg_abc")
print(item)


#### Delete an Item
Delete an item form a conversation with the given IDs

*Specs:* 
- conversation_id: the id of the conversation that contains the item
- item_id: the id of the item to retrieve

from openai import OpenAI
client = OpenAI()

conversation = client.conversations.items.delete("conv_123", "msg_abc")
print(conversation)


### Prompt Enhancing
The idea of this section is to build a tool that allows us to enhance poorly written user prompts who have no idea about prompt engineering. 
This tool must understand the target of the user and build on top of it an improved prompt that follows the following structure:

1. Identity
You are a helpful assistant who provides clear and concise answers.

2. Instructions
* Only respond with complete sentences.
* Avoid technical jargon unless requested.
* If the answer isn’t known, say so explicitly.

3. Examples Including Output Format
Q: What is the capital of France?
A: Paris.

Q: What is the color of the sun?
A: Yellow.

4. Context
Current date: November 9, 2025.





*Specs:* 
