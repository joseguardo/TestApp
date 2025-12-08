import asyncio
from typing import List, Dict, Optional, Type
from pydantic import BaseModel
import sys
from pathlib import Path

# Add tools directory to path
tools_path = Path(__file__).parent.parent.parent.parent.parent.parent / "tools" / "src"
sys.path.insert(0, str(tools_path))

from tools.openai.responses.client import ResponsesClient
from app.models import FieldDefinition
from app.services.schema_generator import SchemaGenerator


class AIGenerationResult:
    """Result of AI generation for a single field"""
    def __init__(
        self,
        field_name: str,
        content: str,
        prompt_used: str,
        status: str,
        error_message: Optional[str] = None
    ):
        self.field_name = field_name
        self.content = content
        self.prompt_used = prompt_used
        self.status = status
        self.error_message = error_message

    def to_dict(self):
        return {
            "field_name": self.field_name,
            "content": self.content,
            "prompt_used": self.prompt_used,
            "status": self.status,
            "error_message": self.error_message
        }


class AIGenerationService:
    """Handles AI content generation with concurrency control"""

    def __init__(self, max_concurrent: int = 3):
        self.max_concurrent = max_concurrent
        self.openai_client = ResponsesClient()
        self.schema_generator = SchemaGenerator()
        self.semaphore = asyncio.Semaphore(max_concurrent)

    async def generate_field_content(
        self,
        prompt: str,
        field: FieldDefinition,
        file_ids: List[str],
        schema: Type[BaseModel]
    ) -> AIGenerationResult:
        """
        Generate content for a single field using OpenAI.

        Args:
            prompt: User-defined prompt for generation
            field: Field definition with metadata
            file_ids: List of OpenAI file IDs to include as context
            schema: Pydantic model for response validation

        Returns:
            AIGenerationResult with generated content or error
        """
        async with self.semaphore:
            try:
                # Prepare the full prompt with field context
                full_prompt = self._build_prompt(prompt, field)

                # Build content with prompt and files
                content = [{"type": "input_text", "text": full_prompt}]
                for file_id in file_ids:
                    content.append({"type": "input_file", "file_id": file_id})

                messages = [{"role": "user", "content": content}] if file_ids else full_prompt

                # Run synchronous OpenAI call in thread pool
                loop = asyncio.get_event_loop()
                response = await loop.run_in_executor(
                    None,
                    lambda: self.openai_client.generate(
                        input=messages,
                        schema=schema
                    )
                )

                # Extract content from structured response
                content = response.content if hasattr(response, 'content') else str(response)

                return AIGenerationResult(
                    field_name=field.name,
                    content=content,
                    prompt_used=full_prompt,
                    status="success"
                )

            except Exception as e:
                return AIGenerationResult(
                    field_name=field.name,
                    content="",
                    prompt_used=prompt,
                    status="failed",
                    error_message=str(e)
                )

    def _build_prompt(self, user_prompt: str, field: FieldDefinition) -> str:
        """Build comprehensive prompt with field metadata"""
        parts = [user_prompt]

        if field.description:
            parts.append(f"\nField description: {field.description}")

        if field.example:
            parts.append(f"\nExample: {field.example}")

        return "\n".join(parts)

    def _substitute_field_references(
        self,
        prompt: str,
        generated_content: Dict[str, str]
    ) -> str:
        """
        Replace {field_name} placeholders with actual generated content.

        Args:
            prompt: Prompt potentially containing {field_name} references
            generated_content: Dict mapping field names to their generated content

        Returns:
            Prompt with placeholders substituted with actual content
        """
        result = prompt
        for field_name, content in generated_content.items():
            placeholder = f"{{{field_name}}}"
            if placeholder in result:
                # Truncate very long content to avoid exceeding context limits
                truncated_content = content[:1000] + "..." if len(content) > 1000 else content
                result = result.replace(placeholder, truncated_content)
        return result

    async def generate_all_fields_sequential(
        self,
        fields: List[FieldDefinition],
        prompts: Dict[str, Dict],
        all_file_ids: List[str]
    ) -> List[AIGenerationResult]:
        """
        Generate content for fields sequentially with context from previous fields.

        This enables prompts to reference content from earlier fields using {field_name} syntax.

        Args:
            fields: List of field definitions (in generation order)
            prompts: Dict mapping field names to prompt data
            all_file_ids: List of all uploaded file IDs (for global scope)

        Returns:
            List of AIGenerationResult objects
        """
        results = []
        generated_content = {}  # Track generated content for substitution

        # Generate fields one by one
        for field in fields:
            prompt_data = prompts.get(field.name)
            if not prompt_data:
                # Skip fields without prompts
                continue

            # Get the prompt and substitute references to previous fields
            original_prompt = prompt_data["prompt"]
            substituted_prompt = self._substitute_field_references(
                original_prompt,
                generated_content
            )

            # Determine which files to use
            if prompt_data["file_scope"] == "global":
                file_ids = all_file_ids
            else:
                file_ids = prompt_data.get("selected_files", [])

            # Create schema for this field
            schema = self.schema_generator.create_field_schema(field)

            # Generate content for this field
            result = await self.generate_field_content(
                prompt=substituted_prompt,
                field=field,
                file_ids=file_ids,
                schema=schema
            )

            # Store generated content for next iterations
            if result.status == "success":
                generated_content[field.name] = result.content

            results.append(result)

        return results

    async def generate_all_fields(
        self,
        template_id: str,
        fields: List[FieldDefinition],
        prompts: Dict[str, Dict],
        all_file_ids: List[str],
        sequential: bool = False
    ) -> List[AIGenerationResult]:
        """
        Generate content for all fields (parallel or sequential).

        Args:
            template_id: Template identifier
            fields: List of field definitions
            prompts: Dict mapping field names to prompt data
            all_file_ids: List of all uploaded file IDs (for global scope)
            sequential: If True, generate sequentially with context. If False, parallel.

        Returns:
            List of AIGenerationResult objects
        """
        if sequential:
            # Sequential generation with context passing
            return await self.generate_all_fields_sequential(
                fields=fields,
                prompts=prompts,
                all_file_ids=all_file_ids
            )

        # Original parallel generation logic
        # Create schemas for all fields
        schemas = self.schema_generator.create_batch_schema(fields)

        # Create tasks for parallel generation
        tasks = []
        for field in fields:
            prompt_data = prompts.get(field.name)
            if not prompt_data:
                # Skip fields without prompts
                continue

            # Determine which files to use
            if prompt_data["file_scope"] == "global":
                file_ids = all_file_ids
            else:
                file_ids = prompt_data.get("selected_files", [])

            # Create generation task
            task = self.generate_field_content(
                prompt=prompt_data["prompt"],
                field=field,
                file_ids=file_ids,
                schema=schemas[field.name]
            )
            tasks.append(task)

        # Execute all tasks in parallel (with semaphore limiting concurrency)
        results = await asyncio.gather(*tasks, return_exceptions=False)

        return results

    async def regenerate_single_field(
        self,
        field: FieldDefinition,
        prompt: str,
        file_scope: str,
        selected_files: List[str],
        all_file_ids: List[str]
    ) -> AIGenerationResult:
        """
        Regenerate content for a single field.

        Args:
            field: Field definition
            prompt: User prompt
            file_scope: "global" or "selected"
            selected_files: List of selected file IDs
            all_file_ids: All available file IDs

        Returns:
            AIGenerationResult
        """
        # Determine file IDs
        file_ids = all_file_ids if file_scope == "global" else selected_files

        # Create schema for this field
        schema = self.schema_generator.create_field_schema(field)

        # Generate content
        result = await self.generate_field_content(
            prompt=prompt,
            field=field,
            file_ids=file_ids,
            schema=schema
        )

        return result
