"""This is the file where I'll store all of the tools available for the agent to call"""

import os
from typing import Optional, List, Dict, Any
from langchain_core.tools import tool
from dotenv import load_dotenv
from src.agent.rag_chain import RAGChain

load_dotenv()

# Try to import Tavily (I want to set up a Google or SerpApi at some point))
try:
    from langchain_tavily import TavilySearchResults
    TAVILY_AVAILABLE = True
except ImportError:
    try:
        from langchain_community.tools.tavily_search import TavilySearchResults
        TAVILY_AVAILABLE = True
    except ImportError:
        TAVILY_AVAILABLE = False


# Initialize RAG chain for note search (lazy initialization)
_rag_chain: Optional[RAGChain] = None


def get_rag_chain() -> RAGChain:
    """This gets or creates the RAG chain instance"""
    global _rag_chain
    if _rag_chain is None:
        _rag_chain = RAGChain()
    return _rag_chain


# Initialize the search tool
tavily_api_key = os.getenv("TAVILY_API_KEY")
tavily_search = None

if TAVILY_AVAILABLE and tavily_api_key:
    try:
        tavily_search = TavilySearchResults(
            max_results=5,
            search_depth="basic",
            tavily_api_key=tavily_api_key
        )
    except Exception as e:
        print(f"Warning: Could not initialize Tavily search: {e}")
        tavily_search = None


@tool
def search_notes(query: str) -> str:
    """
    This is the tool the agent will use to search through the notes the user has added to the knowledge base. 
    
    THIS IS YOUR PRIMARY SOURCE OF INFORMATION. Try using this tool first for EVERY question posed by the user.
    Examples of the notes added to the knowledge base currently include self-development books and content from sources like (not comprehensive):
    - Atomic Habits by James Clear
    - Emotional Intelligence by Daniel Goleman
    - Principles by Ray Dalio
    - Influence and Presuasion by Robert Cialdini
    - Bill Walsh Leadership Principles
    - Other books on career, productivity, and personal development
    
    ALWAYS use this tool FIRST before providing any answer. The user will have a heavy preference for answers based on these notes above any general information.  
    
    
    Args:
        query: The search query to find relevant information in the notes
        
    Returns a formatted string with the relevant information from the notes, including source citations.
        Sources are included at the end in the format: **Sources from your notes:** followed by filenames.
        Always cite these sources when providing information.  When the author is listed in the notes, frame it as "As Bill Walsh would say...."
    """
    try:
        rag = get_rag_chain()
        result = rag.generate_response(query, return_sources=True)
        
        response = result['response']
        
        # Add source information prominently at the beginning and end
        if result['sources']:
            sources_list = [s['filename'] for s in result['sources']]
            # Add sources header at the beginning
            source_header = f"**Based on advice from:** {', '.join([s['filename'] for s in result['sources']])}\n\n"
            response = source_header + response
            
            # Add detailed sources at the end
            response += f"\n\n---\n**Sources cited:**\n"
            for source in result['sources']:
                response += f"📄 {source['filename']}\n"
        else:
            response = "**No relevant information found in your notes for this query.**\n\n" + response
        
        return response
    except Exception as e:
        return f"Error searching notes: {str(e)}"


@tool
def web_search(query: str) -> str:
    """
    Use this tool to search the web for current information, news, or general knowledge, especially when the user asks about:
    - Current events or recent news
    - General knowledge where relevant content is not found in the knowledge base 
    - Real-time information (weather, stock prices, etc.)
    - Information that might have changed recently
    
    Args:
        query: The search query to find information on the web
        
    Returns a formatted string with search results from the web
    """
    if not tavily_search:
        return "Web search is not available. Please set TAVILY_API_KEY in your .env file."
    
    try:
        results = tavily_search.invoke({"query": query})
        
        if not results:
            return "No results found for the search query."
        
        formatted_results = []
        for i, result in enumerate(results, 1):
            title = result.get("title", "No title")
            url = result.get("url", "")
            content = result.get("content", "")
            
            formatted_results.append(
                f"[Result {i}]\n"
                f"Title: {title}\n"
                f"URL: {url}\n"
                f"Content: {content}\n"
            )
        
        return "\n---\n\n".join(formatted_results)
    except Exception as e:
        return f"Error performing web search: {str(e)}"


def get_available_tools() -> List:
    """
    This will provide a list of available tools for the agent to use.
    
    Returns a list of tool objects
    """
    tools = [search_notes]
    
    if tavily_search:
        tools.append(web_search)
    
    return tools


def get_tool_descriptions() -> str:
    """
    This will get descriptions of all available tools, beyond just a list of tool names.
    
    Returns a formatted string describing available tools
    """
    descriptions = [
        "1. search_notes(query): Search through the user's personal notes and knowledge base. "
        "Use this for questions about career advice, productivity tips, or any content in their saved notes.",
    ]
    
    if tavily_search:
        descriptions.append(
            "2. web_search(query): Search the web for current information, news, or general knowledge. "
            "Use this for current events, real-time information, or topics not in the user's notes."
        )
    
    return "\n".join(descriptions)

