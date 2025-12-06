"""Main ingestion pipeline for processing and storing documents"""

from pathlib import Path
from typing import List, Dict, Any, Optional
import sys
import os

# Add project root to path for imports
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from config.settings import NOTES_DIR
from src.ingestion.document_loader import DocumentLoader
from src.ingestion.text_splitter import TextSplitter
from src.ingestion.vector_store import VectorStore


class IngestionPipeline:
    """This is the pipeline for ingesting documents into the vector store.  I'm still tweaking some of these parameters, like chunk size, overlap, etc. but starting with something basic that matches the size of text I personally think I want.
    I THINK for my use I can get away with smaller chunks, but will re-visit later.
    
    """
    
    def __init__(
        self,
        notes_directory: Optional[Path] = None,
        chunk_size: int = 1000,
        chunk_overlap: int = 200,
        collection_name: str = "personal_assistant_notes"
    ):
        """
        Initialize the ingestion pipeline.
        
        Args:
            notes_directory: Directory containing notes (this will default to config)
            chunk_size
            chunk_overlap
            collection_name
        """
        self.notes_directory = Path(notes_directory or NOTES_DIR)
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.collection_name = collection_name
        
        # Initialize components
        self.document_loader = DocumentLoader()
        self.text_splitter = TextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap
        )
        self.vector_store = VectorStore(collection_name=collection_name)
    
    def ingest_directory(
        self,
        directory: Optional[Path] = None,
        clear_existing: bool = False,
        verbose: bool = True
    ) -> Dict[str, Any]:
        """
        This is where I'll ingest all the documents from a given directory.
        
        Args:
            directory (defaults to notes_directory)
            clear_existing: Whether to clear existing collection before ingesting
            verbose: you can print progress messages if you want to
            
        Returns a dictionary with ingestion statistics
        """
        directory = Path(directory or self.notes_directory)
        
        if not directory.exists():
            raise ValueError(f"Directory not found: {directory}")
        
        if verbose:
            print(f"Loading documents from: {directory}")
        
        # Load all the documents from the directory
        documents = self.document_loader.load_directory(directory)
        
        if not documents:
            print("No documents found to ingest!")
            return {
                'documents_loaded': 0,
                'chunks_created': 0,
                'chunks_stored': 0
            }
        
        if verbose:
            print(f"Loaded {len(documents)} document(s)")
        
        # This will clear the existing collection you want to start fresh
        if clear_existing:
            if verbose:
                print("Clearing existing collection...")
            self.vector_store.delete_collection()
            # Now I'll re-initialize vector store after deleting it
            self.vector_store = VectorStore(collection_name=self.collection_name)
        
        # Split the documents we just loaded into chunks - also adding reminder of the chunk settings used
        if verbose:
            print(f"Splitting documents into chunks (size: {self.chunk_size}, overlap: {self.chunk_overlap})...")
        
        chunks = self.text_splitter.split_documents(documents, add_metadata=True)
        
        if verbose:
            print(f"Created {len(chunks)} chunk(s)")
        
        # Store chunks in vector database
        if verbose:
            print(f"Storing chunks in vector database...")
        
        try:
            chunk_ids = self.vector_store.add_documents(chunks)
            
            if verbose:
                print(f"Successfully stored {len(chunk_ids)} chunk(s)")
                
                # Show updated information about the collection you just created 
                info = self.vector_store.get_collection_info()
                print(f"   Collection Info:")
                print(f"   Collection: {info['collection_name']}")
                print(f"   Total documents: {info['document_count']}")
                print(f"   Embedding model: {info['embedding_model']}")
        except Exception as e:
            print(f"Error storing chunks: {str(e)}")
            raise
        
        return {
            'documents_loaded': len(documents),
            'chunks_created': len(chunks),
            'chunks_stored': len(chunk_ids)
        }
    
    def ingest_file(
        self,
        file_path: Path,
        verbose: bool = True
    ) -> Dict[str, Any]:
        """
        You can also use the below to ingest a just a single file individually if you want to
        
        Args:
            file_path: path to the file to ingest
            verbose: whether to print progress messages
            
        Returns a dictionary with ingestion statistics
        """
        file_path = Path(file_path)
        
        if verbose:
            print(f"Loading document: {file_path.name}")
        
        # Load your document
        document = self.document_loader.load_document(file_path)
        
        # Split the doc into chunks
        if verbose:
            print(f"Splitting into chunks...")
        
        chunks = self.text_splitter.split_document(document, add_metadata=True)
        
        if verbose:
            print(f"Created {len(chunks)} chunk(s)")
        
        # Store the created chunks
        if verbose:
            print(f"Storing new chunks...")
        
        chunk_ids = self.vector_store.add_documents(chunks)
        
        if verbose:
            print(f"Successfully stored {len(chunk_ids)} chunk(s)")
        
        return {
            'documents_loaded': 1,
            'chunks_created': len(chunks),
            'chunks_stored': len(chunk_ids)
        }
    
    def test_search(self, query: str, k: int = 3) -> List[Dict[str, Any]]:
        """
        After ingesting everything into the vector store, test it with a search query.
        
        Args:
            query: Search query
            k: Number of relevant results to return
            
        Returns the list of search results
        """
        print(f"\n Testing search with query: '{query}'")
        results = self.vector_store.search(query, k=k)
        
        print(f"Found {len(results)} result(s):\n")
        for i, result in enumerate(results, 1):
            print(f"Result {i} (score: {result['score']:.4f}):")
            print(f"  Source: {result['metadata'].get('source', 'unknown')}")
            print(f"  Preview: {result['content'][:200]}...")
            print()
        
        return results


def main():
    """This is the main entry point for the ingestion script"""
    import argparse
    
    parser = argparse.ArgumentParser(
        description="Ingest documents into the vector store"
    )
    parser.add_argument(
        '--directory',
        type=str,
        default=None,
        help='Add the directory containing documents to ingest (default: data/notes)'
    )
    parser.add_argument(
        '--file',
        type=str,
        default=None,
        help='the single file you want to ingest'
    )
    parser.add_argument(
        '--clear',
        action='store_true',
        help='This will clear existing collection before ingesting'
    )
    parser.add_argument(
        '--chunk-size',
        type=int,
        default=1000,
        help='Chunk size in characters (this will default to 1000)'
    )
    parser.add_argument(
        '--chunk-overlap',
        type=int,
        default=200,
        help='Chunk overlap in characters (this will default to 200)'
    )
    parser.add_argument(
        '--test-query',
        type=str,
        default=None,
        help='This will test the vector store with a search query after you ingest everything'
    )
    
    args = parser.parse_args()
    
    # Initialize pipeline
    pipeline = IngestionPipeline(
        chunk_size=args.chunk_size,
        chunk_overlap=args.chunk_overlap
    )
    
    try:
        # Ingest documents
        if args.file:
            stats = pipeline.ingest_file(Path(args.file))
        else:
            stats = pipeline.ingest_directory(
                directory=Path(args.directory) if args.directory else None,
                clear_existing=args.clear
            )
        
        # Test the search if requested
        if args.test_query:
            pipeline.test_search(args.test_query)
        
        print("\nIngestion has completed successfully!")
        
    except Exception as e:
        print(f"\nError during ingestion: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()

