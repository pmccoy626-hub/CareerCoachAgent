"""Test a specific query to see what the agent returns"""

from src.agent.rag_chain import RAGChain

query = "What should I do when I'm feeling hesitant to do something?"

print("="*80)
print(f"Testing Query: {query}")
print("="*80)

# Initialize RAG chain
rag = RAGChain(top_k=5)

# Get retrieval results first
print("\n1. RETRIEVAL RESULTS:")
print("-" * 80)
context_chunks = rag.retrieve_context(query)
print(f"Retrieved {len(context_chunks)} chunks:\n")

for i, chunk in enumerate(context_chunks, 1):
    print(f"Rank {i} (Score: {chunk.get('score', 'N/A')}):")
    print(f"  Source: {chunk['metadata'].get('filename', 'unknown')}")
    print(f"  Preview: {chunk['content'][:200]}...")
    print()

# Get full response
print("\n2. AGENT RESPONSE:")
print("-" * 80)
result = rag.generate_response(query, return_sources=True)

print(result['response'])

print("\n3. SOURCES CITED:")
print("-" * 80)
if result['sources']:
    for source in result['sources']:
        print(f"  - {source['filename']}")
else:
    print("  No sources cited")

print("\n4. FULL CONTEXT SENT TO LLM:")
print("-" * 80)
formatted_context = rag.format_context(context_chunks)
print(formatted_context[:2000] + "..." if len(formatted_context) > 2000 else formatted_context)




