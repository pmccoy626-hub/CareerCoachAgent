"""AI Agent module with RAG and tool-calling"""

from .rag_chain import RAGChain
from .agent import PersonalAssistantAgent
from .tools import search_notes, web_search, get_available_tools

__all__ = ['RAGChain', 'PersonalAssistantAgent', 'search_notes', 'web_search', 'get_available_tools']
