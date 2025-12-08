from typing import Type, Dict, List
from pydantic import BaseModel, Field, create_model, ConfigDict
from app.models import FieldDefinition


class SchemaGenerator:
    """Creates dynamic Pydantic models for AI response validation"""

    @staticmethod
    def create_field_schema(field: FieldDefinition) -> Type[BaseModel]:
        """
        Create a dynamic Pydantic model for a single field.

        The model includes:
        - content: The generated text for the field
        - metadata: Optional additional context
        """
        field_description = field.description or f"Content for {field.name}"
        if field.example:
            field_description += f" (e.g., {field.example})"

        # Create dynamic model with field name as class name
        model_name = f"{field.name.replace(' ', '_').replace('-', '_')}_Schema"

        DynamicModel = create_model(
            model_name,
            content=(str, Field(..., description=field_description))
        )
        DynamicModel.model_config = ConfigDict(extra='forbid')
        return DynamicModel

    @staticmethod
    def create_batch_schema(fields: List[FieldDefinition]) -> Dict[str, Type[BaseModel]]:
        """
        Create dynamic Pydantic models for multiple fields.

        Returns:
            Dict mapping field names to their schema models
        """
        schemas = {}
        for field in fields:
            schemas[field.name] = SchemaGenerator.create_field_schema(field)
        return schemas

    @staticmethod
    def get_schema_json(schema: Type[BaseModel]) -> dict:
        """Get JSON schema representation for OpenAI API"""
        return schema.model_json_schema()
