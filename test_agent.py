"""Test script for the agent with tool-calling"""

from src.agent.agent import PersonalAssistantAgent


def main():
    """Test the agent with various queries"""
    print("🤖 Initializing Personal Assistant Agent...")
    agent = PersonalAssistantAgent(verbose=True)
    
    print("\n" + "="*60)
    print("Testing Agent with Tool-Calling")
    print("="*60 + "\n")
    
    # Test queries that should use different tools
    test_queries = [
        # Should use search_notes
        "What are some key principles for career success from my notes?",
        # Should use web_search
        "What's the latest news about AI developments?",
        # Might use both or search_notes
        "How can I improve my productivity?",
    ]
    
    for i, query in enumerate(test_queries, 1):
        print(f"\n{'='*60}")
        print(f"Query {i}: {query}")
        print("="*60)
        
        try:
            result = agent.chat(query)
            
            print(f"\n📝 Response:")
            print(result['response'])
            
            if result.get('intermediate_steps'):
                print(f"\n🔧 Tools used: {len(result['intermediate_steps'])} step(s)")
                for step in result['intermediate_steps']:
                    if len(step) >= 2:
                        tool_name = step[0].tool if hasattr(step[0], 'tool') else str(step[0])
                        print(f"  - {tool_name}")
        except Exception as e:
            print(f"❌ Error: {str(e)}")
            import traceback
            traceback.print_exc()
        
        print()


if __name__ == "__main__":
    main()






