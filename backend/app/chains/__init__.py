"""LangChain components for Socrates."""

from app.chains.raptor_summarizer import RaptorSummarizer
from app.chains.framework_extractor import FrameworkExtractor
from app.chains.socratic_chat import SocraticChatChain
from app.chains.crossbook_connector import CrossBookConnector

__all__ = [
    "RaptorSummarizer",
    "FrameworkExtractor",
    "SocraticChatChain",
    "CrossBookConnector"
]
