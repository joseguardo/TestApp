"""Prompt enhancement tool for improving user prompts."""
from typing import Optional
from datetime import datetime
from tools.base import Tool


class PromptEnhancer(Tool):
    """
    Enhances poorly written prompts into well-structured, effective prompts.

    Follows best practices: Identity, Instructions, Examples, and Context.
    """

    def __init__(self, model: str = "gpt-5-mini"):
        """
        Initialize the PromptEnhancer.

        Args:
            model: Model to use for enhancement
        """
        super().__init__()
        self.api_key = self.require_env("OPENAI_API_KEY")
        self.model = model
        self._client = None

    def _get_client(self):
        """Get or create OpenAI client."""
        if self._client is None:
            try:
                from openai import OpenAI
            except ImportError:
                raise ImportError(
                    "openai package required. Install: pip install openai"
                )
            self._client = OpenAI(api_key=self.api_key)
        return self._client

    def enhance(
        self,
        user_prompt: str,
        include_examples: bool = True,
        include_context: bool = True,
        custom_identity: Optional[str] = None
    ) -> str:
        """
        Enhance a user prompt into a well-structured prompt.

        Args:
            user_prompt: The original user prompt to enhance
            include_examples: Include example Q&A in enhanced prompt
            include_context: Include contextual information (like current date)
            custom_identity: Custom identity to use (overrides default)

        Returns:
            Enhanced prompt string

        Example:
            >>> enhancer = PromptEnhancer()
            >>> original = "tell me about python"
            >>> enhanced = enhancer.enhance(original)
            >>> print(enhanced)
        """
        client = self._get_client()

        # Build enhancement prompt
        system_prompt = self._build_system_prompt()
        user_message = self._build_user_message(
            user_prompt,
            include_examples,
            include_context,
            custom_identity
        )

        # Generate enhanced prompt
        response = client.responses.create(
            model=self.model,
            input=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message}
            ]
        )

        return response.output_text

    async def aenhance(
        self,
        user_prompt: str,
        include_examples: bool = True,
        include_context: bool = True,
        custom_identity: Optional[str] = None
    ) -> str:
        """Async version of enhance."""
        return self.enhance(
            user_prompt=user_prompt,
            include_examples=include_examples,
            include_context=include_context,
            custom_identity=custom_identity
        )

    def _build_system_prompt(self) -> str:
        """Build the system prompt for enhancement."""
        return """You are an expert prompt engineer. Your task is to transform poorly written or vague user prompts into well-structured, effective prompts that follow best practices.

A well-structured prompt includes:

1. **Identity**: Clear role definition for the AI
2. **Instructions**: Specific guidelines and constraints
3. **Examples**: Sample inputs and expected outputs (when helpful)
4. **Context**: Relevant background information

Transform the user's intent into a clear, actionable prompt. Maintain their original goal while adding structure and clarity."""

    def _build_user_message(
        self,
        user_prompt: str,
        include_examples: bool,
        include_context: bool,
        custom_identity: Optional[str]
    ) -> str:
        """Build the user message for enhancement."""
        parts = [
            f"Original prompt: {user_prompt}",
            "",
            "Please enhance this prompt following this structure:",
            ""
        ]

        # Identity section
        if custom_identity:
            parts.append(f"1. Identity: {custom_identity}")
        else:
            parts.append("1. Identity: Define an appropriate role for the AI")

        # Instructions section
        parts.append("2. Instructions: List clear, specific guidelines")

        # Examples section
        if include_examples:
            parts.append("3. Examples: Provide 2-3 example Q&A pairs showing expected format")
        else:
            parts.append("3. Examples: (Skip examples)")

        # Context section
        if include_context:
            current_date = datetime.now().strftime("%B %d, %Y")
            parts.append(f"4. Context: Include relevant context (e.g., Current date: {current_date})")
        else:
            parts.append("4. Context: (Skip context)")

        parts.extend([
            "",
            "Return ONLY the enhanced prompt text, ready to use directly."
        ])

        return "\n".join(parts)

    def enhance_with_template(
        self,
        user_prompt: str,
        identity: str,
        instructions: list[str],
        examples: Optional[list[dict]] = None,
        context: Optional[dict] = None
    ) -> str:
        """
        Enhance a prompt using a specific template structure.

        Args:
            user_prompt: Original user prompt
            identity: AI role/identity
            instructions: List of instruction strings
            examples: Optional list of {"input": "...", "output": "..."} dicts
            context: Optional dict of contextual key-value pairs

        Returns:
            Structured prompt string

        Example:
            >>> enhancer = PromptEnhancer()
            >>> prompt = enhancer.enhance_with_template(
            ...     user_prompt="Explain Python",
            ...     identity="You are a helpful programming tutor",
            ...     instructions=["Be concise", "Use simple language"],
            ...     examples=[{"input": "What is a list?", "output": "A list is..."}],
            ...     context={"level": "beginner"}
            ... )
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
        if context:
            parts.append("# Context")
            for key, value in context.items():
                parts.append(f"{key.replace('_', ' ').title()}: {value}")
            parts.append("")

        # User prompt
        parts.append("# Task")
        parts.append(user_prompt)

        return "\n".join(parts)
