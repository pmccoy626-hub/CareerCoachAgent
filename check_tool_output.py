"""Check what the search_notes tool returns"""

from src.agent.tools import search_notes

query = "What should I do when I'm feeling hesitant to do something?"

print("="*80)
print("CHECKING search_notes TOOL OUTPUT")
print("="*80)

result = search_notes.invoke({'query': query})

print(f"\nTool output length: {len(result)} characters")
print(f"\n{'='*80}")
print("FULL TOOL OUTPUT:")
print("="*80)
print(result)

print(f"\n{'='*80}")
print("SEARCHING FOR 'hesitant' TEXT:")
print("="*80)

idx = result.lower().find('hesitant')
if idx != -1:
    print(f"Found 'hesitant' at position {idx}")
    print(f"\nContext around 'hesitant' (200 chars before and after):")
    print("-" * 80)
    start = max(0, idx - 200)
    end = min(len(result), idx + 300)
    print(result[start:end])
    
    # Check if complete
    if 'step for growth' in result[idx:idx+200].lower():
        print("\n✅ Tool output contains COMPLETE text ('step for growth' found)")
    else:
        print("\n❌ Tool output appears INCOMPLETE (missing 'step for growth')")
        # Show what we actually have
        print(f"\nWhat we have after 'hesitant':")
        print(repr(result[idx:idx+150]))
else:
    print("❌ 'hesitant' text not found in tool output!")




