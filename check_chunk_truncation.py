"""Check if chunk is being truncated during retrieval or formatting"""

from src.agent.rag_chain import RAGChain
import json

query = "What should I do when I'm feeling hesitant to do something?"

print("="*80)
print("CHECKING FOR TRUNCATION")
print("="*80)

rag = RAGChain(top_k=5)
context_chunks = rag.retrieve_context(query)

# Find chunk 4 (the one with the hesitant text)
chunk_4 = None
for chunk in context_chunks:
    if "hesitant" in chunk['content'].lower():
        chunk_4 = chunk
        break

if chunk_4:
    print(f"\nFound chunk with 'hesitant' text")
    print(f"Score: {chunk_4.get('score')}")
    print(f"Source: {chunk_4['metadata'].get('filename')}")
    print(f"\nFull content length: {len(chunk_4['content'])} characters")
    
    # Find the exact line
    lines = chunk_4['content'].split('\n')
    for i, line in enumerate(lines):
        if 'hesitant' in line.lower():
            print(f"\n{'='*80}")
            print(f"LINE WITH 'hesitant' (line {i+1}):")
            print("="*80)
            print(repr(line))  # Use repr to see exact characters
            print(f"\nDisplayed:")
            print(line)
            print(f"\nLength: {len(line)} characters")
            
            # Check if it's complete
            if 'step for growth' in line.lower():
                print("✅ Line appears COMPLETE - contains 'step for growth'")
            else:
                print("❌ Line appears INCOMPLETE - missing 'step for growth'")
            
            # Show surrounding lines
            print(f"\n{'='*80}")
            print("SURROUNDING CONTEXT:")
            print("="*80)
            start = max(0, i-2)
            end = min(len(lines), i+3)
            for j in range(start, end):
                marker = ">>> " if j == i else "    "
                print(f"{marker}Line {j+1}: {lines[j]}")
    
    # Now check how it's formatted for the LLM
    print(f"\n{'='*80}")
    print("HOW IT APPEARS IN FORMATTED CONTEXT:")
    print("="*80)
    formatted = rag.format_context(context_chunks)
    
    # Find the hesitant line in formatted context
    if 'hesitant' in formatted.lower():
        idx = formatted.lower().find('hesitant')
        start = max(0, idx - 100)
        end = min(len(formatted), idx + 300)
        print(formatted[start:end])
        
        # Check if truncated
        if 'step for growth' in formatted[idx:idx+200].lower():
            print("\n✅ Formatted context contains complete text")
        else:
            print("\n❌ Formatted context appears truncated")
else:
    print("Could not find chunk with 'hesitant' text")




