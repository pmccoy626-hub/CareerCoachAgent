"""Quick script to check vector DB status"""
from src.ingestion.vector_store import VectorStore

vs = VectorStore()
info = vs.get_collection_info()
print(f"Current collection: {info['collection_name']}")
print(f"Documents in DB: {info['document_count']}")






