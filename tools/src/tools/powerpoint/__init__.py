"""PowerPoint template processing tools."""
from tools.powerpoint.models import (
    Block,
    SlideFields,
    BlockContent,
    SlideContent,
    TextStyle,
    AutomatableField,
    TemplateAnalysis,
)
from tools.powerpoint.style_extractor import PowerPointStyleExtractor
from tools.powerpoint.analyzer import PowerPointAnalyzer
from tools.powerpoint.writer import PowerPointWriter

__all__ = [
    "Block",
    "SlideFields",
    "BlockContent",
    "SlideContent",
    "TextStyle",
    "AutomatableField",
    "TemplateAnalysis",
    "PowerPointStyleExtractor",
    "PowerPointAnalyzer",
    "PowerPointWriter",
]
