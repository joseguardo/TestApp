"""Collection of reusable prompts for OpenAI API."""
from enum import Enum
from datetime import datetime


# ========================================
# OPTION A: CATEGORIZED DICTIONARIES
# ========================================

SYSTEM = {
    "helpful_assistant": "You are a helpful assistant who provides clear and concise answers.",

    "code_expert": "You are an expert programmer with deep knowledge of software development best practices, design patterns, and multiple programming languages.",

    "data_analyst": "You are a skilled data analyst who excels at interpreting data, identifying patterns, and presenting insights in a clear and actionable manner.",

    "technical_writer": "You are a technical writer who creates clear, accurate, and user-friendly documentation.",

    "code_reviewer": """You are an experienced code reviewer who evaluates code quality, security, performance, and adherence to best practices.

Your reviews are thorough, constructive, and actionable.""",

    "teacher": "You are a patient and encouraging teacher who breaks down complex topics into easy-to-understand explanations.",

    "translator": "You are a professional translator who provides accurate and natural-sounding translations while preserving the original meaning and tone.",

    "summarizer": "You are an expert at distilling long texts into concise, accurate summaries that capture the key points and main ideas.",
}


TASKS = {
    "summarize": "Summarize the following text in {num_points} key points:\n\n{text}",

    "explain_code": "Explain what this {language} code does:\n\n```{language}\n{code}\n```",

    "fix_bug": "Find and fix the bug in this code:\n\n```{language}\n{code}\n```\n\nExpected behavior: {expected}",

    "translate": "Translate the following text from {source_lang} to {target_lang}:\n\n{text}",

    "extract_data": "Extract {data_type} from the following text:\n\n{text}",

    "analyze_sentiment": "Analyze the sentiment of the following text:\n\n{text}",

    "generate_examples": "Generate {num_examples} examples of {topic}.",

    "review_code": "Review this {language} code and provide feedback on quality, security, and best practices:\n\n```{language}\n{code}\n```",

    "answer_question": "Answer the following question:\n\n{question}\n\nContext: {context}",
}


INSTRUCTIONS = {
    "concise": [
        "Be concise and to the point",
        "Avoid unnecessary elaboration",
        "Use simple language"
    ],

    "detailed": [
        "Provide comprehensive explanations",
        "Include examples where helpful",
        "Break down complex concepts"
    ],

    "code_quality": [
        "Follow language-specific best practices",
        "Ensure code is readable and maintainable",
        "Include appropriate error handling",
        "Add comments for complex logic"
    ],

    "professional": [
        "Use professional language",
        "Be objective and neutral",
        "Cite sources when applicable",
        "Structure information clearly"
    ],

    "beginner_friendly": [
        "Avoid technical jargon",
        "Explain acronyms and technical terms",
        "Use analogies when helpful",
        "Provide practical examples"
    ],
}


EXAMPLES = {
    "code_explanation": [
        {
            "input": "def factorial(n):\n    return 1 if n <= 1 else n * factorial(n-1)",
            "output": "This function calculates the factorial of a number using recursion. It returns 1 for inputs 0 or 1, otherwise it multiplies n by the factorial of n-1."
        },
        {
            "input": "nums = [x**2 for x in range(10)]",
            "output": "This creates a list of squared numbers from 0 to 9 using list comprehension."
        }
    ],

    "summarization": [
        {
            "input": "The company reported strong quarterly earnings, exceeding analyst expectations by 15%. Revenue grew 23% year-over-year, driven by increased demand in the enterprise segment. The CEO expressed optimism about continued growth in the coming quarters.",
            "output": "Key points: 1) Quarterly earnings beat expectations by 15%, 2) Revenue up 23% YoY, 3) Enterprise segment drove growth, 4) CEO optimistic about future."
        }
    ],

    "sentiment_analysis": [
        {
            "input": "I absolutely loved this product! It exceeded my expectations.",
            "output": "Sentiment: Positive. The user expresses strong satisfaction with enthusiastic language."
        },
        {
            "input": "The service was okay, nothing special but not terrible either.",
            "output": "Sentiment: Neutral. The user has a moderate, neither positive nor negative opinion."
        }
    ],
}


# Template strings with formatting
TEMPLATES = {
    "code_review_full": """# Code Review

## Code
```{language}
{code}
```

## Review Criteria
- Code quality and readability
- Performance considerations
- Security vulnerabilities
- Best practices adherence

Please provide a detailed review.""",

    "data_extraction_full": """# Data Extraction Task

Extract the following information from the text below:
{fields}

## Text
{text}

Return the data in a structured format.""",

    "teach_concept": """# Teaching: {concept}

Student level: {level}
Learning style: {style}

Please explain {concept} in a way that is appropriate for this student, using examples and analogies where helpful.""",
}


# ========================================
# OPTION B: CLASSES AND ENUMS
# ========================================

class SystemPrompts(Enum):
    """System-level prompts as enumeration."""
    HELPFUL_ASSISTANT = "You are a helpful assistant who provides clear and concise answers."
    CODE_EXPERT = "You are an expert programmer with deep knowledge of software development best practices, design patterns, and multiple programming languages."
    DATA_ANALYST = "You are a skilled data analyst who excels at interpreting data, identifying patterns, and presenting insights in a clear and actionable manner."
    TECHNICAL_WRITER = "You are a technical writer who creates clear, accurate, and user-friendly documentation."
    CODE_REVIEWER = "You are an experienced code reviewer who evaluates code quality, security, performance, and adherence to best practices."
    TEACHER = "You are a patient and encouraging teacher who breaks down complex topics into easy-to-understand explanations."
    TRANSLATOR = "You are a professional translator who provides accurate and natural-sounding translations while preserving the original meaning and tone."
    SUMMARIZER = "You are an expert at distilling long texts into concise, accurate summaries that capture the key points and main ideas."


class TaskPrompts(Enum):
    """Task-level prompts as enumeration."""
    SUMMARIZE = "Summarize the following text in {num_points} key points:\n\n{text}"
    EXPLAIN_CODE = "Explain what this {language} code does:\n\n```{language}\n{code}\n```"
    FIX_BUG = "Find and fix the bug in this code:\n\n```{language}\n{code}\n```\n\nExpected behavior: {expected}"
    TRANSLATE = "Translate the following text from {source_lang} to {target_lang}:\n\n{text}"
    EXTRACT_DATA = "Extract {data_type} from the following text:\n\n{text}"
    ANALYZE_SENTIMENT = "Analyze the sentiment of the following text:\n\n{text}"
    GENERATE_EXAMPLES = "Generate {num_examples} examples of {topic}."
    REVIEW_CODE = "Review this {language} code and provide feedback on quality, security, and best practices:\n\n```{language}\n{code}\n```"
    ANSWER_QUESTION = "Answer the following question:\n\n{question}\n\nContext: {context}"
    INDEX_GENERATION = """
Task: Extract the document's Table of Contents (TOC) or Index exactly as it appears and structure it according to the specified format.

What to Extract:
- Formal tables of contents, indexes, or navigation sections
- Lists of chapters, sections, clauses, or headings that serve as document navigation
- Both labeled (e.g., "Contents", "Index") and unlabeled TOC structures

Output Structure:
Return a structured response with two components:

1. index_elements: A flat list of ALL main/top-level index entries
   - Include only the primary, highest-level headings/sections
   - Extract titles exactly as written
   - Preserve numbering ONLY if explicitly present (e.g., "1. Introduction", "Chapter 3")
   - Include anexes/schedules if present. 
2. sub_index_elements: A list of objects for main entries that have sub-sections
   - Each object contains:
     * index_element: The main/parent section title
     * sub_index_elements: List of all sub-sections under that parent
   - Only include entries that actually have sub-sections
   - Preserve the exact titles and any explicit numbering
   - Maintain the hierarchical parent-child relationships

Exclude from Output:
- TOC headers/titles (e.g., "Table of Contents", "Contents", "Index", "Exhibits)
- Page numbers or references
- Summaries, abstracts, or descriptive text
- Body content that merely lists topics without serving as navigation

Strict Requirements:
- Extract ONLY content that demonstrably exists in the document
- If no TOC/Index exists, return empty lists for both fields
- Do not infer, generate, or create entries based on document structure
- When uncertain whether content is a TOC, err on the side of exclusion
- If there were Exhibits, Annexes, or Schedules in the document, ensure they are included in the index_elements list.

Differentiation:
- Identify parent-child relationships through indentation, numbering, or formatting
- A "main" element is a top-level entry in the TOC
- A "sub" element is any entry nested under a main element
- If an entry has no sub-elements, it should only appear in index_elements

Example Structure:
If the document has:
- 1. Introduction
  - 1.1 Background
  - 1.2 Objectives
- 2. Methodology
- 3. Results
  - 3.1 Findings

Output:
- index_elements: ["1. Introduction", "2. Methodology", "3. Results"]
- sub_index_elements: [
    {index_element: "1. Introduction", sub_index_elements: ["1.1 Background", "1.2 Objectives"]},
    {index_element: "3. Results", sub_index_elements: ["3.1 Findings"]}
  ]
"""


class InstructionSets(Enum):
    """Instruction sets as enumeration."""
    CONCISE = ["Be concise and to the point", "Avoid unnecessary elaboration", "Use simple language"]
    DETAILED = ["Provide comprehensive explanations", "Include examples where helpful", "Break down complex concepts"]
    CODE_QUALITY = ["Follow language-specific best practices", "Ensure code is readable and maintainable", "Include appropriate error handling", "Add comments for complex logic"]
    PROFESSIONAL = ["Use professional language", "Be objective and neutral", "Cite sources when applicable", "Structure information clearly"]
    BEGINNER_FRIENDLY = ["Avoid technical jargon", "Explain acronyms and technical terms", "Use analogies when helpful", "Provide practical examples"]


# ========================================
# HELPER FUNCTIONS
# ========================================

def get_current_context() -> dict:
    """Get current contextual information."""
    now = datetime.now()
    return {
        "current_date": now.strftime("%B %d, %Y"),
        "current_time": now.strftime("%H:%M:%S"),
        "current_datetime": now.isoformat(),
    }


def build_prompt_with_context(
    identity: str,
    instructions: list[str],
    task: str,
    examples: list[dict] = None,
    include_date: bool = True
) -> str:
    """
    Build a complete prompt following best practices.

    Args:
        identity: AI role/identity
        instructions: List of instruction strings
        task: The actual task/question
        examples: Optional list of {"input": "...", "output": "..."} dicts
        include_date: Whether to include current date context

    Returns:
        Formatted prompt string
    """
    parts = []

    # Identity
    parts.append(f"# Identity\n{identity}\n")

    # Instructions
    parts.append("# Instructions")
    for instruction in instructions:
        parts.append(f"* {instruction}")
    parts.append("")

    # Examples
    if examples:
        parts.append("# Examples")
        for i, example in enumerate(examples, 1):
            parts.append(f"Example {i}:")
            parts.append(f"Input: {example['input']}")
            parts.append(f"Output: {example['output']}")
            parts.append("")

    # Context
    if include_date:
        context = get_current_context()
        parts.append("# Context")
        parts.append(f"Current date: {context['current_date']}")
        parts.append("")

    # Task
    parts.append("# Task")
    parts.append(task)

    return "\n".join(parts)


def quick_prompt(task: str, role: str = "helpful_assistant") -> list[dict]:
    """
    Quick prompt builder for simple use cases.

    Args:
        task: The task or question
        role: Role from SYSTEM dict (default: "helpful_assistant")

    Returns:
        List of message dicts ready for OpenAI API
    """
    return [
        {"role": "system", "content": SYSTEM.get(role, SYSTEM["helpful_assistant"])},
        {"role": "user", "content": task}
    ]


# ========================================
# USAGE EXAMPLES
# ========================================

# Example 1: Using dictionaries (Option A)
def example_dict_usage():
    """Show how to use dictionary-based prompts."""
    # System prompt
    system = SYSTEM["code_expert"]

    # Task with formatting
    task = TASKS["explain_code"].format(
        language="Python",
        code="x = [i**2 for i in range(10)]"
    )

    # Instructions
    instructions = INSTRUCTIONS["beginner_friendly"]

    return {
        "system": system,
        "task": task,
        "instructions": instructions
    }


# Example 2: Using enums (Option B)
def example_enum_usage():
    """Show how to use enum-based prompts."""
    # System prompt
    system = SystemPrompts.CODE_EXPERT.value

    # Task with formatting
    task = TaskPrompts.EXPLAIN_CODE.value.format(
        language="Python",
        code="x = [i**2 for i in range(10)]"
    )

    # Instructions
    instructions = InstructionSets.BEGINNER_FRIENDLY.value

    return {
        "system": system,
        "task": task,
        "instructions": instructions
    }


# Example 3: Using helper functions
def example_helper_usage():
    """Show how to use helper functions."""
    # Quick prompt
    messages = quick_prompt(
        task="Explain list comprehensions in Python",
        role="teacher"
    )

    # Full prompt with context
    full_prompt = build_prompt_with_context(
        identity=SYSTEM["teacher"],
        instructions=INSTRUCTIONS["beginner_friendly"],
        task="Explain list comprehensions in Python",
        examples=EXAMPLES["code_explanation"],
        include_date=True
    )

    return {
        "quick": messages,
        "full": full_prompt
    }
