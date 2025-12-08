from pydantic import BaseModel, model_validator
from typing import List, Optional, Dict
from datetime import datetime


class FieldDefinition(BaseModel):
    """Represents a fillable field in the template"""
    name: str  # Field name (extracted from template tag or same as template)
    template: str  # Original template tag
    description: Optional[str] = None
    example: Optional[str] = None

    @model_validator(mode='before')
    @classmethod
    def extract_name_from_template(cls, data):
        # Backward compatibility: if name is not provided, extract from template
        if isinstance(data, dict):
            if 'name' not in data or data['name'] is None:
                if 'template' in data:
                    import re
                    match = re.search(r'<template:\s*([^,>]+)', data['template'])
                    data['name'] = match.group(1).strip() if match else data['template']
        return data


class TemplateAnalysisResponse(BaseModel):
    """Response after analyzing a template"""
    template_id: str
    fields: List[FieldDefinition]
    slide_count: int
    saved: bool = False
    document_type: str = "pptx"  # "pptx" or "docx"


class TemplateSummary(BaseModel):
    """Summary of a saved template"""
    id: str
    name: str
    original_filename: str
    upload_date: str
    fields_count: int
    slide_count: int
    document_type: Optional[str] = "pptx"  # Backward compatible

    @model_validator(mode='before')
    @classmethod
    def default_document_type(cls, data):
        if isinstance(data, dict) and 'document_type' not in data:
            data['document_type'] = 'pptx'
        return data


class TemplateDetail(BaseModel):
    """Detailed template information including fields"""
    id: str
    name: str
    original_filename: str
    upload_date: str
    fields_count: int
    slide_count: int
    fields: List[FieldDefinition]
    document_type: Optional[str] = "pptx"  # Backward compatible

    @model_validator(mode='before')
    @classmethod
    def default_document_type(cls, data):
        if isinstance(data, dict) and 'document_type' not in data:
            data['document_type'] = 'pptx'
        return data


class ContentItem(BaseModel):
    """User-provided content for a specific field"""
    template: str
    content: str


class GenerateRequest(BaseModel):
    """Request to generate a filled presentation"""
    template_id: str
    output_filename: str
    content: List[ContentItem]


class GenerateResponse(BaseModel):
    """Response after generating presentation"""
    presentation_id: str
    download_url: str
    filename: str


class FileMetadata(BaseModel):
    """Metadata for an uploaded file"""
    file_id: str
    filename: str
    original_name: str
    upload_date: str
    size: int
    file_type: str
    openai_status: str


class FileUploadResponse(BaseModel):
    """Response after file upload"""
    file_id: str
    filename: str
    original_name: str
    size: int
    message: str


class FieldPromptData(BaseModel):
    """Prompt data for a single field"""
    prompt: str
    file_scope: str  # "global" or "selected"
    selected_files: List[str] = []  # file_ids


class SavePromptsRequest(BaseModel):
    """Request to save field prompts"""
    prompts: Dict[str, FieldPromptData]
    auto_generated: bool = False  # Track if prompts were auto-generated


class FieldPromptResponse(BaseModel):
    """Response with field prompts"""
    template_id: str
    prompts: Dict[str, FieldPromptData]


class AIGeneratedContent(BaseModel):
    """AI-generated content for a field"""
    field_name: str
    content: str
    prompt_used: str
    status: str  # "success" or "failed"
    error_message: Optional[str] = None


class GenerationRequest(BaseModel):
    """Request to generate AI content for all fields"""
    template_id: str


class RegenerateFieldRequest(BaseModel):
    """Request to regenerate a single field"""
    prompt: str
    file_scope: str  # "global" or "selected"
    selected_files: List[str] = []


class UpdateFieldContentRequest(BaseModel):
    """Request to update field content after review"""
    field_name: str
    content: str


class ReviewedContent(BaseModel):
    """Reviewed and approved field content"""
    field_name: str
    content: str
    approved: bool = True


class PromptFeedback(BaseModel):
    """User feedback on generated content"""
    rating: Optional[str] = None  # "positive" or "negative"
    feedback_text: Optional[str] = None


class SinglePromptRefinementRequest(BaseModel):
    """Request to refine a single field's prompt"""
    field_name: str
    original_prompt: str
    generated_content: str
    feedback: PromptFeedback


class BatchPromptRefinementRequest(BaseModel):
    """Request to refine multiple prompts at once"""
    refinements: List[SinglePromptRefinementRequest]


class RefinedPromptResult(BaseModel):
    """Result of prompt refinement"""
    field_name: str
    status: str  # "success" or "failed"
    refined_prompt: Optional[str] = None
    original_prompt: Optional[str] = None
    error: Optional[str] = None


class BatchRefinementResponse(BaseModel):
    """Response with multiple refined prompts"""
    results: List[RefinedPromptResult]
    total_refined: int
    total_failed: int
