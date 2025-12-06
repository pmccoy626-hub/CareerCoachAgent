"""This is the file where I'll set up the Vector store, starting with ChromaDB for now but ultimately want to get to pinecone or supabase"""

from pathlib import Path
from typing import List, Dict, Any, Optional
import chromadb
from chromadb.config import Settings
from langchain_openai import OpenAIEmbeddings
from langchain_chroma import Chroma
from config.settings import CHROMA_DB_PATH, EMBEDDING_MODEL, OPENAI_API_KEY


class VectorStore:
    """This creates the vector store for document embeddings"""
    
    def __init__(
        self,
        collection_name: str = "personal_assistant_notes",
        persist_directory: Optional[str] = None,
        embedding_model: Optional[str] = None
    ):
        """
        This initializes the vector store.
        
        Args:
            collection_name: Name of the ChromaDB collection
            persist_directory: Directory to persist the database (there is a default in the config file)
            embedding_model: Embedding model name (there is a default in the config file)
        """
        self.collection_name = collection_name
        self.persist_directory = Path(persist_directory or CHROMA_DB_PATH)
        self.embedding_model = embedding_model or EMBEDDING_MODEL
        
        # Now I'll initialize the embeddings
        self.embeddings = OpenAIEmbeddings(
            model=self.embedding_model,
            openai_api_key=OPENAI_API_KEY
        )
        
        # Initialize the vector store (using Chroma for now)
        self.vectorstore = Chroma(
            collection_name=collection_name,
            embedding_function=self.embeddings,
            persist_directory=str(self.persist_directory)
        )
    
    def add_documents(
        self,
        documents: List[Dict[str, Any]],
        ids: Optional[List[str]] = None
    ) -> List[str]:
        """
        This will add documents to the vector store.
        
        Args:
            documents: List of dictionaries with 'content' and 'metadata' keys
            ids: Optional list of unique IDs for each document
            
        Returns a list of document IDs that were added
        """
        # Extract texts and metadatas
        texts = [doc['content'] for doc in documents]
        metadatas = [doc.get('metadata', {}) for doc in documents]
        
        # Generate the IDs
        if ids is None:
            ids = [
                f"{metadata.get('source', 'unknown')}_{metadata.get('chunk_index', i)}"
                for i, metadata in enumerate(metadatas)
            ]
        
        # Add to vector store (persistence is automatic with persist_directory)
        document_ids = self.vectorstore.add_texts(
            texts=texts,
            metadatas=metadatas,
            ids=ids
        )
        
        return document_ids
  
    # Now I'm going to set up the search function to find related content based on the query provided
    def search(
        self,
        query: str,
        k: int = 5,
        filter_metadata: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        This will search for similar documents.
        
        Args:
            query: Search query text
            k: Number of results to return
            filter_metadata: Optional metadata filters
            
        Returns a list of dictionaries with 'content', 'metadata', and 'score' keys
        """
        # This will perform the similarity search
        if filter_metadata:
            results = self.vectorstore.similarity_search_with_score(
                query=query,
                k=k,
                filter=filter_metadata
            )
        else:
            results = self.vectorstore.similarity_search_with_score(
                query=query,
                k=k
            )
        
        # Format results
        formatted_results = []
        for doc, score in results:
            formatted_results.append({
                'content': doc.page_content,
                'metadata': doc.metadata,
                'score': float(score)
            })
        
        return formatted_results
    
    def delete_collection(self):
        """This will delete the entire collection so be very careful running this"""
        # Delete the persistent client
        persistent_client = chromadb.PersistentClient(
            path=str(self.persist_directory)
        )
        try:
            persistent_client.delete_collection(name=self.collection_name)
        except Exception as e:
            print(f"Error deleting the collection: {e}")
        
        # Reinitialize the vectorstore
        self.vectorstore = Chroma(
            collection_name=self.collection_name,
            embedding_function=self.embeddings,
            persist_directory=str(self.persist_directory)
        )
    
    def get_collection_info(self) -> Dict[str, Any]:
        """This will pull some basic information about the collection"""
        collection = self.vectorstore._collection
        count = collection.count()
        
        return {
            'collection_name': self.collection_name,
            'document_count': count,
            'persist_directory': str(self.persist_directory),
            'embedding_model': self.embedding_model
        }

