"""Reusable Pydantic models for OpenAI structured outputs."""
from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime


# ========================================
# SIMPLE MODELS (No Field descriptions)
# ========================================

class SimpleSummary(BaseModel):
    """Basic summary without field descriptions."""
    title: str
    main_points: List[str]
    word_count: int


class SimpleTask(BaseModel):
    """Basic task without field descriptions."""
    description: str
    priority: str
    due_date: str
    assigned_to: str


class SimpleContact(BaseModel):
    """Basic contact without field descriptions."""
    name: str
    email: str
    phone: str
    company: str


# ========================================
# INTERMEDIATE MODELS (Field with simple descriptions)
# ========================================

class Article(BaseModel):
    """Article extraction with basic field descriptions."""
    title: str = Field(..., description="The article title")
    author: str = Field(..., description="Author name")
    publication_date: str = Field(..., description="Publication date")
    summary: str = Field(..., description="Brief summary of the article")
    main_topics: List[str] = Field(..., description="List of main topics covered")
    sentiment: str = Field(..., description="Overall sentiment: positive, negative, or neutral")


class CodeExample(BaseModel):
    """Code example with basic field descriptions."""
    language: str = Field(..., description="Programming language")
    code: str = Field(..., description="The actual code snippet")
    explanation: str = Field(..., description="What the code does")
    output_example: str = Field(..., description="Expected output when run")


class CalendarEvent(BaseModel):
    """Calendar event with basic field descriptions."""
    name: str = Field(..., description="Event name")
    date: str = Field(..., description="Event date")
    time: str = Field(..., description="Event time")
    location: str = Field(..., description="Event location")
    participants: List[str] = Field(..., description="List of participant names")
    description: Optional[str] = Field(None, description="Optional event description")


class Invoice(BaseModel):
    """Invoice data with basic field descriptions."""
    invoice_number: str = Field(..., description="Unique invoice number")
    date: str = Field(..., description="Invoice date")
    vendor: str = Field(..., description="Vendor name")
    total_amount: float = Field(..., description="Total amount")
    items: List[str] = Field(..., description="List of items or services")


# ========================================
# ADVANCED MODELS (Field with validators, patterns, constraints)
# ========================================

class Person(BaseModel):
    """
    Advanced person model with validation and constraints.

    Demonstrates: patterns, min/max length, examples, constraints.
    """
    full_name: str = Field(
        ...,
        description="Person's full name",
        min_length=2,
        max_length=100,
        examples=["John Smith", "María García"]
    )
    email: str = Field(
        ...,
        description="Email address",
        pattern=r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$',
        examples=["john.smith@example.com"]
    )
    phone: str = Field(
        ...,
        description="Phone number in E.164 format",
        pattern=r'^\+?[1-9]\d{1,14}$',
        examples=["+1234567890", "+34612345678"]
    )
    age: Optional[int] = Field(
        None,
        description="Age in years",
        ge=0,
        le=150,
        examples=[25, 42]
    )
    occupation: Optional[str] = Field(
        None,
        description="Current occupation or job title",
        max_length=100
    )
    skills: List[str] = Field(
        default_factory=list,
        description="List of professional skills",
        max_length=50
    )


class DetailedCodeReview(BaseModel):
    """
    Advanced code review model with structured feedback.

    Demonstrates: nested models, enums, scoring.
    """
    overall_quality: int = Field(
        ...,
        description="Overall code quality score",
        ge=1,
        le=10,
        examples=[7, 9]
    )
    strengths: List[str] = Field(
        ...,
        description="What the code does well",
        min_length=1,
        max_length=200
    )
    weaknesses: List[str] = Field(
        ...,
        description="Areas needing improvement",
        max_length=200
    )
    security_issues: List[str] = Field(
        default_factory=list,
        description="Security vulnerabilities found",
        max_length=500
    )
    performance_notes: List[str] = Field(
        default_factory=list,
        description="Performance optimization suggestions",
        max_length=300
    )
    best_practices: bool = Field(
        ...,
        description="Whether code follows language best practices"
    )
    recommended_changes: List[str] = Field(
        ...,
        description="Specific changes to implement",
        min_length=1,
        max_length=500
    )
    confidence_level: str = Field(
        ...,
        description="Reviewer's confidence in assessment",
        pattern=r'^(low|medium|high)$',
        examples=["high", "medium"]
    )


class StructuredDocument(BaseModel):
    """
    Advanced document extraction with metadata and validation.

    Demonstrates: complex types, date formats, nested lists, constraints.
    """
    document_type: str = Field(
        ...,
        description="Type of document",
        pattern=r'^(invoice|contract|report|email|memo|letter)$',
        examples=["invoice", "contract"]
    )
    title: str = Field(
        ...,
        description="Document title or subject",
        min_length=1,
        max_length=200
    )
    author: Optional[str] = Field(
        None,
        description="Document author or sender",
        max_length=100
    )
    created_date: str = Field(
        ...,
        description="Document creation date in ISO 8601 format",
        pattern=r'^\d{4}-\d{2}-\d{2}$',
        examples=["2024-11-09", "2023-05-15"]
    )
    language: str = Field(
        ...,
        description="Document language code (ISO 639-1)",
        pattern=r'^[a-z]{2}$',
        examples=["en", "es", "fr"]
    )
    summary: str = Field(
        ...,
        description="Executive summary of the document",
        min_length=50,
        max_length=500
    )
    key_entities: List[str] = Field(
        default_factory=list,
        description="Important entities mentioned (people, companies, locations)",
        max_length=100
    )
    topics: List[str] = Field(
        ...,
        description="Main topics or themes",
        min_length=1,
        max_items=10,
        max_length=50
    )
    sentiment: str = Field(
        ...,
        description="Overall document sentiment",
        pattern=r'^(positive|negative|neutral|mixed)$'
    )
    urgency: str = Field(
        ...,
        description="Urgency level",
        pattern=r'^(low|medium|high|critical)$',
        examples=["medium", "high"]
    )
    action_items: List[str] = Field(
        default_factory=list,
        description="Specific actions required or mentioned",
        max_length=200
    )
    word_count: int = Field(
        ...,
        description="Approximate word count",
        ge=0,
        examples=[1500, 3200]
    )
    confidence_score: float = Field(
        ...,
        description="Extraction confidence score",
        ge=0.0,
        le=1.0,
        examples=[0.95, 0.87]
    )


class DataExtraction(BaseModel):
    """
    Advanced data extraction with multiple field types and validation.

    Demonstrates: currency, percentages, URLs, complex validation.
    """
    extracted_date: str = Field(
        ...,
        description="Extraction timestamp in ISO 8601 format",
        pattern=r'^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}$',
        examples=["2024-11-09T14:30:00"]
    )
    source_url: Optional[str] = Field(
        None,
        description="Source URL if applicable",
        pattern=r'^https?://[^\s]+$',
        examples=["https://example.com/page"]
    )
    currency_amounts: List[float] = Field(
        default_factory=list,
        description="Currency amounts found in document",
        examples=[[99.99, 1250.50]]
    )
    percentages: List[float] = Field(
        default_factory=list,
        description="Percentage values found",
        examples=[[15.5, 23.0, 8.75]]
    )
    dates_mentioned: List[str] = Field(
        default_factory=list,
        description="All dates mentioned in ISO format",
        pattern=r'^\d{4}-\d{2}-\d{2}$'
    )
    contact_emails: List[str] = Field(
        default_factory=list,
        description="Email addresses found",
        pattern=r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    )
    phone_numbers: List[str] = Field(
        default_factory=list,
        description="Phone numbers in E.164 format",
        pattern=r'^\+?[1-9]\d{1,14}$'
    )
    key_value_pairs: dict = Field(
        default_factory=dict,
        description="Additional key-value data extracted",
        examples=[{"account_number": "12345", "reference": "REF-001"}]
    )
    accuracy_score: float = Field(
        ...,
        description="Estimated accuracy of extraction",
        ge=0.0,
        le=1.0
    )


# ========================================
# DOMAIN-SPECIFIC MODELS
# ========================================

class MathReasoning(BaseModel):
    """Step-by-step math problem solving."""

    class Step(BaseModel):
        explanation: str = Field(..., description="What happens in this step")
        output: str = Field(..., description="Result of this step")

    steps: List[Step] = Field(..., description="Reasoning steps")
    final_answer: str = Field(..., description="Final answer")


class CodeBugReport(BaseModel):
    """Bug report for code issues."""
    bug_type: str = Field(
        ...,
        description="Type of bug",
        pattern=r'^(syntax|logic|runtime|performance|security)$'
    )
    severity: str = Field(
        ...,
        description="Bug severity",
        pattern=r'^(low|medium|high|critical)$'
    )
    location: str = Field(..., description="Where the bug occurs (line/function)")
    description: str = Field(..., description="What the bug does")
    reproduction_steps: List[str] = Field(..., description="How to reproduce")
    suggested_fix: str = Field(..., description="How to fix it")
    code_snippet: Optional[str] = Field(None, description="Relevant code")


class SentimentAnalysis(BaseModel):
    """Detailed sentiment analysis."""
    overall_sentiment: str = Field(
        ...,
        pattern=r'^(positive|negative|neutral|mixed)$'
    )
    confidence: float = Field(..., ge=0.0, le=1.0)
    positive_aspects: List[str] = Field(default_factory=list)
    negative_aspects: List[str] = Field(default_factory=list)
    emotional_tone: str = Field(
        ...,
        description="Dominant emotional tone",
        examples=["enthusiastic", "frustrated", "calm", "urgent"]
    )
    key_phrases: List[str] = Field(
        ...,
        description="Important phrases that indicate sentiment"
    )
