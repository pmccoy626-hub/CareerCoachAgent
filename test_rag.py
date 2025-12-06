"""Simple test script for the RAG pipeline"""

from src.agent.rag_chain import RAGChain


def main():
    """Test the RAG chain with sample queries"""
    print("🤖 Initializing RAG Chain...")
    rag = RAGChain(top_k=3)
    
    print("\n" + "="*60)
    print("Testing RAG Pipeline")
    print("="*60 + "\n")
    
    # Test queries
    test_queries = [
        "What are some key principles for career success?",
        "How can I improve my productivity?",
        "Tell me about work-life balance"
    ]
    
    for i, query in enumerate(test_queries, 1):
        print(f"\n{'='*60}")
        print(f"Query {i}: {query}")
        print("="*60)
        
        result = rag.generate_response(query, return_sources=True)
        
        print(f"\n📝 Response:")
        print(result['response'])
        
        if result['sources']:
            print(f"\n📚 Sources:")
            for source in result['sources']:
                print(f"  - {source['filename']} (score: {source['score']:.4f})")
        
        print()


if __name__ == "__main__":
    main()






