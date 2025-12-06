"""This will be the main agent file, I'm going to include some tool-calling capabilities as well"""

from typing import List, Dict, Any, Optional
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.runnables import RunnablePassthrough
from config.settings import LLM_MODEL, TEMPERATURE, MAX_TOKENS, OPENAI_API_KEY
from src.agent.tools import get_available_tools, get_tool_descriptions


class PersonalAssistantAgent:
    """AI agent with tool-calling for personal assistant and career coach"""
    
    def __init__(
        self,
        llm_model: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        verbose: bool = False
    ):
        """
        Initialize the agent.
        
        Args:
            llm_model: LLM model name (defaults to config)
            temperature: Temperature for LLM (defaults to config)
            max_tokens: Max tokens for response (defaults to config)
            verbose: Whether to print agent execution steps
        """
        # Initialize LLM
        self.llm = ChatOpenAI(
            model=llm_model or LLM_MODEL,
            temperature=temperature or TEMPERATURE,
            max_tokens=max_tokens or MAX_TOKENS,
            openai_api_key=OPENAI_API_KEY
        )
        
        # Get available tools
        self.tools = get_available_tools()
        
        # Bind tools to LLM
        self.llm_with_tools = self.llm.bind_tools(self.tools)
        
        # Create system prompt
        system_prompt = f"""You are a personal assistant and career coach that helps users by answering questions based EXCLUSIVELY on their personal notes and knowledge base.

CRITICAL RULES:
1. ALWAYS use search_notes FIRST for EVERY question - the user has extensive notes on books including Atomic Habits, Emotional Intelligence, Principles by Ray Dalio, Influence by Cialdini, and many others.
2. NEVER make up information or use general knowledge - ONLY use information from the search_notes tool results
3. If search_notes doesn't find relevant information, say "I couldn't find information about this in your notes" - do NOT make up an answer
4. ALWAYS cite the specific source file(s) when providing information - the search_notes tool includes source filenames
5. Only use web_search for:
   * Current events or recent news (after checking notes first)
   * Real-time information like weather or stock prices
   * Information that is clearly not in their notes (like "what happened today?")
6. When you use search_notes, the response will include source filenames - ALWAYS mention these sources in your answer

You have access to the following tools:
{get_tool_descriptions()}

Your primary job is to help users understand and recall information from their personal notes. Be conversational and helpful, but always ground your answers in their actual notes.
"""
        
        # Create prompt template
        self.prompt = ChatPromptTemplate.from_messages([
            ("system", system_prompt),
            MessagesPlaceholder(variable_name="chat_history", optional=True),
            ("human", "{input}"),
        ])
        
        self.verbose = verbose
    
    def chat(
        self,
        message: str,
        chat_history: Optional[List[Dict[str, str]]] = None
    ) -> Dict[str, Any]:
        """
        Chat with the agent.
        
        Args:
            message: User message
            chat_history: Optional conversation history in format [{"role": "user/assistant", "content": "..."}]
            
        Returns:
            Dictionary with 'response' and 'intermediate_steps' keys
        """
        from langchain_core.messages import HumanMessage, AIMessage, ToolMessage
        
        # Format chat history for LangChain
        formatted_history = []
        if chat_history:
            for msg in chat_history:
                role = msg.get("role", "")
                content = msg.get("content", "")
                if role == "user":
                    formatted_history.append(HumanMessage(content=content))
                elif role == "assistant":
                    formatted_history.append(AIMessage(content=content))
        
        # Create chain
        chain = self.prompt | self.llm_with_tools
        
        # Prepare input
        input_data = {
            "input": message,
            "chat_history": formatted_history if formatted_history else []
        }
        
        # Execute agent with tool calling
        intermediate_steps = []
        max_iterations = 5
        current_message = message
        current_history = formatted_history.copy()
        
        for iteration in range(max_iterations):
            # Get response from LLM
            response = chain.invoke({
                "input": current_message,
                "chat_history": current_history
            })
            
            # Check if LLM wants to use tools
            if hasattr(response, 'tool_calls') and response.tool_calls:
                if self.verbose:
                    print(f"\n[Iteration {iteration + 1}] Tool calls: {[tc['name'] for tc in response.tool_calls]}")
                
                # Add assistant message to history
                current_history.append(response)
                intermediate_steps.append(response.tool_calls)
                
                # Execute tools
                tool_results = []
                for tool_call in response.tool_calls:
                    tool_name = tool_call['name']
                    tool_args = tool_call.get('args', {})
                    
                    # Find the tool
                    tool = None
                    for t in self.tools:
                        if t.name == tool_name:
                            tool = t
                            break
                    
                    if tool:
                        try:
                            result = tool.invoke(tool_args)
                            tool_results.append(ToolMessage(
                                content=str(result),
                                tool_call_id=tool_call.get('id', '')
                            ))
                            if self.verbose:
                                print(f"  Tool {tool_name} executed successfully")
                        except Exception as e:
                            tool_results.append(ToolMessage(
                                content=f"Error: {str(e)}",
                                tool_call_id=tool_call.get('id', '')
                            ))
                            if self.verbose:
                                print(f"  Tool {tool_name} error: {str(e)}")
                    else:
                        tool_results.append(ToolMessage(
                            content=f"Tool {tool_name} not found",
                            tool_call_id=tool_call.get('id', '')
                        ))
                
                # Add tool results to history
                current_history.extend(tool_results)
                # Continue loop to get final response
                current_message = "Based on the tool results, provide a final answer to the user's question."
            else:
                # No more tool calls, return final response
                final_response = response.content if hasattr(response, 'content') else str(response)
                return {
                    "response": final_response,
                    "intermediate_steps": intermediate_steps
                }
        
        # Max iterations reached
        final_response = response.content if hasattr(response, 'content') else str(response)
        return {
            "response": final_response,
            "intermediate_steps": intermediate_steps
        }
    
    def simple_chat(self, message: str) -> str:
        """
        Simple chat interface that returns just the response text.
        
        Args:
            message: User message
            
        Returns:
            Response text
        """
        result = self.chat(message)
        return result["response"]

