"""Example usage of OpenAI tools."""
from tools.openai import ResponsesClient, ConversationClient, PromptEnhancer


# ========================================
# Example 1: ResponsesClient - Simple Text
# ========================================

def example_simple_text():
    """Simple text generation."""
    client = ResponsesClient()

    # Basic generation
    response = client.generate("What is Python?")
    print(f"Response: {response}\n")


# ========================================
# Example 2: ResponsesClient - Structured Output
# ========================================

def example_structured_output():
    """Structured output with Pydantic."""
    from pydantic import BaseModel

    class Answer(BaseModel):
        topic: str
        summary: str
        key_points: list[str]

    client = ResponsesClient()

    # Auto-detects schema and returns typed object
    result = client.generate(
        "Explain what Python is in a structured way",
        schema=Answer
    )

    print(f"Topic: {result.topic}")
    print(f"Summary: {result.summary}")
    print(f"Key points: {', '.join(result.key_points)}\n")


# ========================================
# Example 3: ResponsesClient - Streaming
# ========================================

def example_streaming():
    """Stream responses in real-time."""
    client = ResponsesClient(default_model="gpt-4o-mini")

    print("Streaming response: ", end="", flush=True)
    for chunk in client.stream("Tell me a short joke"):
        print(chunk, end="", flush=True)
    print("\n")


# ========================================
# Example 4: ResponsesClient - File Input
# ========================================

def example_file_input():
    """Process PDF files."""
    client = ResponsesClient()

    # Using file URL
    summary = client.generate_with_file(
        text="Summarize this document in 3 bullet points",
        file_url="https://example.com/document.pdf",
        model="gpt-4o-mini"  # Recommended for files
    )
    print(f"Summary: {summary}\n")


# ========================================
# Example 5: ResponsesClient - Background Task
# ========================================

def example_background():
    """Long-running background task."""
    client = ResponsesClient()

    # Start background task
    task = client.generate_background(
        "Write a detailed analysis of quantum computing",
        model="o3"
    )

    print(f"Task started: {task.id}")
    print(f"Status: {task.status}")

    # Wait for completion (with timeout)
    result = client.wait_for_completion(task, timeout=300)
    print(f"Result: {result}...\n")


# ========================================
# Example 6: ConversationClient - Multi-turn Chat
# ========================================

def example_conversation():
    """Multi-turn conversation with context."""
    client = ConversationClient()

    # Create conversation with metadata
    conv_id = client.create(
        metadata={"user_id": "user_123", "topic": "python_help"}
    )
    print(f"Conversation ID: {conv_id}\n")

    # First turn
    reply1 = client.chat(conv_id, "What is a Python list?")
    print(f"Assistant: {reply1}\n")

    # Second turn (maintains context)
    reply2 = client.chat(conv_id, "How do I add items to it?")
    print(f"Assistant: {reply2}\n")

    # Get conversation history
    history = client.get_history(conv_id)
    print(f"Total messages: {len(history)}\n")


# ========================================
# Example 7: ConversationClient - Manual Control
# ========================================

def example_manual_conversation():
    """Manual conversation management."""
    client = ConversationClient()

    # Create conversation
    conv_id = client.create()

    # Add messages manually
    client.add_message(conv_id, "Hello!", role="user")
    client.add_message(conv_id, "Hi there! How can I help?", role="assistant")
    client.add_message(conv_id, "Tell me about lists", role="user")

    # List all items
    items = client.list_items(conv_id)
    for item in items:
        if item.type == "message":
            print(f"{item.role}: {item.content}")

    # Clear old messages, keep last 5
    deleted = client.clear_history(conv_id, keep_last=5)
    print(f"\nDeleted {deleted} old messages\n")


# ========================================
# Example 8: PromptEnhancer - Improve Prompts
# ========================================

def example_prompt_enhancer():
    """Enhance poorly written prompts."""
    enhancer = PromptEnhancer()

    # Simple enhancement
    poor_prompt = "tell me about python"
    enhanced = enhancer.enhance(poor_prompt)

    print("Original:", poor_prompt)
    print("\nEnhanced:")
    print(enhanced)
    print()


# ========================================
# Example 9: PromptEnhancer - Template Based
# ========================================

def example_prompt_template():
    """Use template for structured prompts."""
    enhancer = PromptEnhancer()

    prompt = enhancer.enhance_with_template(
        user_prompt="Explain recursion",
        identity="You are a patient computer science tutor",
        instructions=[
            "Use simple language",
            "Provide a practical example",
            "Avoid technical jargon"
        ],
        examples=[
            {
                "input": "What is a loop?",
                "output": "A loop repeats code. Example: for i in range(5) runs 5 times."
            }
        ],
        context={"student_level": "beginner", "language": "Python"}
    )

    print(prompt)
    print()


# ========================================
# Example 10: Combined Workflow
# ========================================

def example_combined_workflow():
    """Complete workflow using all tools."""
    # Step 1: Enhance user's vague prompt
    enhancer = PromptEnhancer()
    user_input = "help with code"
    enhanced_prompt = enhancer.enhance(user_input, include_examples=True)

    # Step 2: Start conversation with enhanced prompt
    conv_client = ConversationClient()
    conv_id = conv_client.create(
        initial_messages=[
            {"role": "system", "content": enhanced_prompt}
        ]
    )

    # Step 3: Generate response
    response_client = ResponsesClient()

    # Add user question
    conv_client.add_message(conv_id, "How do I reverse a string in Python?")

    # Use structured output for code examples
    from pydantic import BaseModel

    class CodeExample(BaseModel):
        explanation: str
        code: str
        output_example: str

    # Get structured response
    result = response_client.generate(
        conv_client.get_history(conv_id),
        schema=CodeExample
    )

    print(f"Explanation: {result.explanation}")
    print(f"Code: {result.code}")
    print(f"Output: {result.output_example}")


if __name__ == "__main__":
    print("=" * 60)
    print("OpenAI Tools Examples")
    print("=" * 60)
    print()

    # Run examples (comment out as needed)
    # example_simple_text()
    # example_structured_output()
    # example_streaming()
    # example_file_input()
    # example_background()
    # example_conversation() -> Needs to be reviewed for correctness
    # example_manual_conversation() -> Needs to be reviewed for correctness
    # example_prompt_enhancer()
    # example_prompt_template()
    # example_combined_workflow()
