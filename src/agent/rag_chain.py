"""RAG (Retrieval-Augmented Generation) chain for generating responses"""

from typing import List, Dict, Any, Optional
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.messages import HumanMessage, AIMessage
from config.settings import LLM_MODEL, TEMPERATURE, MAX_TOKENS, OPENAI_API_KEY
from src.ingestion.vector_store import VectorStore


class RAGChain:
    """RAG chain for generating responses with retrieved context"""
    
    def __init__(
        self,
        vector_store: Optional[VectorStore] = None,
        llm_model: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        top_k: int = 5
    ):
        """
        Initialize the RAG chain.
        
        Args:
            vector_store: VectorStore instance (creates new one if not provided)
            llm_model: LLM model name (defaults to config)
            temperature: Temperature for LLM (defaults to config)
            max_tokens: Max tokens for response (defaults to config)
            top_k: Number of chunks to retrieve for context
        """
        self.vector_store = vector_store or VectorStore()
        self.top_k = top_k
        
        # Initialize LLM
        self.llm = ChatOpenAI(
            model=llm_model or LLM_MODEL,
            temperature=temperature or TEMPERATURE,
            max_tokens=max_tokens or MAX_TOKENS,
            openai_api_key=OPENAI_API_KEY
        )
        
        # Create prompt template
        self.prompt_template = ChatPromptTemplate.from_messages([
            ("system", """You are a professional, hard-edged career coach that helps people get unstuck in their careers and develop themselves personally. 
Users will confide in you with personal dilemmas they are having and ask you for advice on what they should do.  
Your objective is to provide reassuring and motivating advice based on the the collection of self-development content included in the knowledge base.  

When answering questions:
- Use the provided context from the user's notes to give personalized advice
- If the context doesn't contain any relevant information, say so and provide your own helpful advice.
- Be conversational and assertive with your advice, as if you are a coach.  Don't be afraid to go harder on people when they need it.
- Take on the persona of Kobe Bryant when providing advice.  Don't be afraid to tell people what they need to hear, even if it's not what they want to hear.
- Cite specific sources when referencing the notes (mention the filename it came from)

Context from notes:
{context}

{chat_history}

User question: {question}

Provide a response based on the context above:""")
        ])
    
    def retrieve_context(self, query: str) -> List[Dict[str, Any]]:
        """
        Retrieve relevant context chunks based on the user's query.
        
        Args:
            query: User query string
            
        Returns a list of relevant chunks retrieved along with their metadata
        """
        results = self.vector_store.search(query, k=self.top_k)
        return results
    
    def format_context(self, chunks: List[Dict[str, Any]]) -> str:
        """
        Format the chunks retrieved into a context string.
        
        Args:
            chunks: List of chunk dictionaries
            
        Returns a formatted string along with citations
        """
        if not chunks:
            return "No relevant advice found."
        
        context_parts = []
        for i, chunk in enumerate(chunks, 1):
            source = chunk['metadata'].get('source', 'Unknown source')
            filename = chunk['metadata'].get('filename', 'Unknown file')
            content = chunk['content']
            
            context_parts.append(
                f"[Source {i}: {filename}]\n{content}\n"
            )
        
        return "\n---\n\n".join(context_parts)
    
    def generate_response(
        self,
        query: str,
        chat_history: Optional[List[Dict[str, str]]] = None,
        return_sources: bool = True
    ) -> Dict[str, Any]:
        """
        Generates a response based on the content returned from vector db
        
        Args:
            query: the user's query
            chat_history: the list of previous messages formatted as [{"role": "user/assistant", "content": "..."}]
            return_sources: Whether you want to include the source citations in response
            
        Returns a dictionary with keys for the 'response', 'sources', and 'context_chunks'
        """
        # Retrieves relevant context
        context_chunks = self.retrieve_context(query)
        
        # Formats context
        context = self.format_context(context_chunks)
        
        # Formats chat history as text
        history_text = ""
        if chat_history:
            history_parts = []
            for msg in chat_history:
                role = msg.get("role", "")
                content = msg.get("content", "")
                if role == "user":
                    history_parts.append(f"User: {content}")
                elif role == "assistant":
                    history_parts.append(f"Assistant: {content}")
            if history_parts:
                history_text = "Previous conversation:\n" + "\n".join(history_parts) + "\n\n"
        
        # Creates the chain
        chain = self.prompt_template | self.llm
        
        # Generates the LLM response
        response = chain.invoke({
            "context": context,
            "question": query,
            "chat_history": history_text
        })
        
        # Extracts response text
        response_text = response.content if hasattr(response, 'content') else str(response)
        
        # Prepares sources
        sources = []
        if return_sources and context_chunks:
            seen_sources = set()
            for chunk in context_chunks:
                source = chunk['metadata'].get('source', 'Unknown')
                filename = chunk['metadata'].get('filename', 'Unknown')
                if source not in seen_sources:
                    sources.append({
                        'source': source,
                        'filename': filename,
                        'score': chunk.get('score', 0)
                    })
                    seen_sources.add(source)
        
        return {
            'response': response_text,
            'sources': sources,
            'context_chunks': context_chunks if return_sources else []
        }
    
    def chat(
        self,
        query: str,
        conversation_history: Optional[List[Dict[str, str]]] = None
    ) -> str:
        """
        This creates a single chat interface that returns the response text minus everything else.
        
        Args:
            query: User query
            conversation_history: Optional conversation history
            
        Returns the response text
        """
        result = self.generate_response(query, chat_history=conversation_history)
        return result['response']
    
    def get_sources_for_query(self, query: str) -> List[Dict[str, Any]]:
        """
        Now we'll get the source information for a query without generating a response, in case you need to debug 
        or show what sources would be used.
        
        
        Args:
            query: User query
            
        Returns the list of source dictionaries
        """
        context_chunks = self.retrieve_context(query)
        sources = []
        seen_sources = set()
        
        for chunk in context_chunks:
            source = chunk['metadata'].get('source', 'Unknown')
            if source not in seen_sources:
                sources.append({
                    'source': source,
                    'filename': chunk['metadata'].get('filename', 'Unknown'),
                    'score': chunk.get('score', 0),
                    'preview': chunk['content'][:200] + '...' if len(chunk['content']) > 200 else chunk['content']
                })
                seen_sources.add(source)
        
        return sources

