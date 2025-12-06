"""This is the file where I'll set up the text splitter to split uploaded files into chunks
I plan on using the Recursive Character Splitter from LangChain, and for now I think I want to use paragraphs as my splitting method.

"""

from typing import List, Dict, Any
from langchain_text_splitters import RecursiveCharacterTextSplitter


class TextSplitter:
    """Split loaded documents into chunks that can be embedded in vector store"""
    
    def __init__(
        self,
        chunk_size: int = 1000,
        chunk_overlap: int = 200,
        separators: List[str] = None
    ):
        """
        This initializes the text splitter.
        
        Args:
            chunk_size: Maximum size of each chunk in characters
            chunk_overlap: Number of characters to overlap between chunks
            separators: List of separators to use for splitting (in order of preference)
        I'm setting chunk size to 1,000 and overlap to 200 for now but I'll adjust them once I get MVP up and running.
        """
        if separators is None:
            separators = ["\n\n", "\n", ". ", " ", ""]
        
        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            separators=separators,
            length_function=len,
        )
    
    def split_document(
        self,
        document: Dict[str, Any],
        add_metadata: bool = True
    ) -> List[Dict[str, Any]]:
        """
        This splits a document into chunks.
        
        Args:
            document: Dictionary with 'content' and 'metadata' keys
            add_metadata: Whether to add metadata to each chunk
            
        Returns a list of chunk dictionaries with 'content' and 'metadata'
        """
        content = document['content']
        metadata = document.get('metadata', {})
        
        # Splits the text
        chunks = self.splitter.split_text(content)
        
        # Creates chunk documents with metadata
        chunk_documents = []
        for i, chunk_text in enumerate(chunks):
            chunk_metadata = {
                'chunk_index': i,
                'total_chunks': len(chunks),
            }
            
            if add_metadata:
                # Add the original document metadata to the chunk
                chunk_metadata.update(metadata)
            
            chunk_documents.append({
                'content': chunk_text,
                'metadata': chunk_metadata
            })
        
        return chunk_documents
    
    def split_documents(
        self,
        documents: List[Dict[str, Any]],
        add_metadata: bool = True
    ) -> List[Dict[str, Any]]:
        """
        This splits documents into chunks.
        
        Args:
            documents: List of document dictionaries
            add_metadata: Whether to add metadata to each chunk
            
        Returns a list of all of the chunk dictionaries
        """
        all_chunks = []
        
        for document in documents:
            chunks = self.split_document(document, add_metadata=add_metadata)
            all_chunks.extend(chunks)
        
        return all_chunks

