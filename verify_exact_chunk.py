"""Verify the exact chunk content from the database"""

from src.ingestion.vector_store import VectorStore

print("="*80)
print("VERIFYING EXACT CHUNK CONTENT FROM DATABASE")
print("="*80)

vs = VectorStore()

# Search for the chunk
query = "hesitant scared step for growth"
results = vs.search(query, k=10)

print(f"\nFound {len(results)} results\n")

for i, result in enumerate(results, 1):
    if 'hesitant' in result['content'].lower() or 'scared' in result['content'].lower():
        print(f"{'='*80}")
        print(f"RESULT {i} (Score: {result['score']:.4f})")
        print(f"{'='*80}")
        print(f"Source: {result['metadata'].get('filename', 'unknown')}")
        print(f"Chunk Index: {result['metadata'].get('chunk_index', 'unknown')}")
        print(f"\nEXACT CONTENT (using repr to show all characters):")
        print("-" * 80)
        print(repr(result['content']))
        print(f"\nDISPLAYED CONTENT:")
        print("-" * 80)
        print(result['content'])
        print(f"\nLength: {len(result['content'])} characters")
        
        # Check for the specific line
        lines = result['content'].split('\n')
        for line_num, line in enumerate(lines, 1):
            if 'hesitant' in line.lower() or 'scared' in line.lower():
                print(f"\n{'='*80}")
                print(f"LINE {line_num} WITH 'hesitant'/'scared':")
                print("="*80)
                print(f"Raw (repr): {repr(line)}")
                print(f"Displayed: {line}")
                print(f"Length: {len(line)} chars")
                
                # Check if complete
                if 'step for growth' in line.lower():
                    print("✅ COMPLETE - contains 'step for growth'")
                elif 'step' in line.lower():
                    print("⚠️  Contains 'step' but may be incomplete")
                    # Show what comes after 'step'
                    step_idx = line.lower().find('step')
                    print(f"   After 'step': {repr(line[step_idx:])}")
                else:
                    print("❌ INCOMPLETE - missing 'step for growth'")
                    # Show end of line
                    print(f"   Line ends with: {repr(line[-50:])}")
        
        print("\n")




