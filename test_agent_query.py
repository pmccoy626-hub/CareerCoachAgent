"""Test the full agent (with tools) to see what it returns"""

from src.agent.agent import PersonalAssistantAgent

query = "What should I do when I'm feeling hesitant to do something?"

print("="*80)
print(f"Testing Full Agent with Query: {query}")
print("="*80)

# Initialize agent
agent = PersonalAssistantAgent(verbose=True)

# Get response
print("\nGetting response from agent...\n")
result = agent.chat(query)

print("\n" + "="*80)
print("AGENT RESPONSE:")
print("="*80)
print(result['response'])

print("\n" + "="*80)
print("INTERMEDIATE STEPS (Tool Calls):")
print("="*80)
if result.get('intermediate_steps'):
    for i, step in enumerate(result['intermediate_steps'], 1):
        print(f"\nStep {i}: {step}")
else:
    print("No tool calls made")




