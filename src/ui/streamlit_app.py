"""This will be the MVP UI for the Career Coach Agent.  Doing it with Streamlit for now but may upgrade to something more advanced later."""

import streamlit as st
import sys
from pathlib import Path
import os

# Adds project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.agent.agent import PersonalAssistantAgent
from src.ingestion.ingest import IngestionPipeline
from config.settings import NOTES_DIR


# Page configuration
st.set_page_config(
    page_title="Career Coach Agent",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        margin-bottom: 1rem;
    }
    .stChatMessage {
        padding: 1rem;
    }
    .source-badge {
        display: inline-block;
        padding: 0.25rem 0.5rem;
        background-color: #4caf50;
        color: white;
        border-radius: 0.25rem;
        font-size: 0.75rem;
        margin: 0.25rem 0.25rem 0.25rem 0;
    }
    .sidebar .sidebar-content {
        background-color: #f8f9fa;
    }
    </style>
""", unsafe_allow_html=True)


def initialize_session_state():
    """Initialize session state variables"""
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "agent" not in st.session_state:
        st.session_state.agent = None
    if "ingestion_pipeline" not in st.session_state:
        st.session_state.ingestion_pipeline = None


def initialize_agent():
    """Initializes the agent if it's not already initialized"""
    if st.session_state.agent is None:
        try:
            with st.spinner("Mamba Incoming..."):
                st.session_state.agent = PersonalAssistantAgent(verbose=False)
            return True
        except Exception as e:
            st.error(f"Error initializing agent: {str(e)}")
            return False
    return True


def initialize_ingestion():
    """Initialize ingestion pipeline"""
    if st.session_state.ingestion_pipeline is None:
        st.session_state.ingestion_pipeline = IngestionPipeline()
    return st.session_state.ingestion_pipeline


def main():
    """This is the main app"""
    initialize_session_state()
    
    # Header
    st.markdown('<h1 class="main-header">🤖 Career Coach</h1>', unsafe_allow_html=True)
    st.markdown("Here to help you chase greatness.  Ask me for advice, and I'll tell you what you NEED to hear, not what you WANT to hear.  Let's Go!")
    
    # Sidebar
    with st.sidebar:
        st.header("⚙️ Settings & Tools")
        
        # Agent status
        if st.session_state.agent:
            st.success("✅ Mamba Ready")
        else:
            st.warning("⚠️ Agent Not Initialized")
            if st.button("Initialize Agent"):
                initialize_agent()
                st.rerun()
        
        st.divider()
        
        # Note upload section
        st.subheader("📚 Manage Notes")
        
        uploaded_files = st.file_uploader(
            "Upload notes (TXT, MD, PDF, DOCX)",
            type=['txt', 'md', 'pdf', 'docx'],
            accept_multiple_files=True
        )
        
        if uploaded_files:
            if st.button("📥 Upload & Ingest Notes"):
                pipeline = initialize_ingestion()
                with st.spinner("Uploading and processing notes..."):
                    saved_files = []
                    for uploaded_file in uploaded_files:
                        # Save file to notes directory
                        file_path = NOTES_DIR / uploaded_file.name
                        with open(file_path, "wb") as f:
                            f.write(uploaded_file.getbuffer())
                        saved_files.append(file_path)
                    
                    # Ingest the new files
                    try:
                        for file_path in saved_files:
                            pipeline.ingest_file(file_path, verbose=False)
                        st.success(f"✅ Successfully uploaded and ingested {len(saved_files)} file(s)!")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error ingesting files: {str(e)}")
        
        st.divider()
        
        # Manual ingestion
        st.subheader("🔄 Re-ingest Notes")
        if st.button("Re-process All Notes"):
            pipeline = initialize_ingestion()
            with st.spinner("Re-processing all notes..."):
                try:
                    stats = pipeline.ingest_directory(clear_existing=True, verbose=False)
                    st.success(f"✅ Processed {stats['documents_loaded']} document(s), created {stats['chunks_created']} chunk(s)")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error: {str(e)}")
        
        st.divider()
        
        # Clears the chat
        if st.button("🗑️ Clear Chat History"):
            st.session_state.messages = []
            st.rerun()
        
        st.divider()
        
        # Info
        st.info("💡 **Tip:** Upload your notes first, then ask for the advice you are looking for.")
    
    # Main chat area
    if not initialize_agent():
        st.error("Please initialize the agent in the sidebar.")
        return
    
    # Display chat history
    for message in st.session_state.messages:
        role = message["role"]
        content = message["content"]
        sources = message.get("sources", [])
        
        with st.chat_message(role):
            st.markdown(content)
            
            # Display sources if available
            if sources:
                st.markdown("**Sources:**")
                for source in sources:
                    st.markdown(f"📄 {source.get('filename', 'Unknown')}")
    
    # Chat input
    if prompt := st.chat_input("Ask me anything..."):
        # Add user message to chat history
        st.session_state.messages.append({"role": "user", "content": prompt})
        
        # Display user message
        with st.chat_message("user"):
            st.markdown(prompt)
        
        # Get agent response
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                try:
                    # Prepare chat history for agent
                    chat_history = [
                        {"role": msg["role"], "content": msg["content"]}
                        for msg in st.session_state.messages[:-1]  # Exclude current message
                    ]
                    
                    # Get response from agent
                    result = st.session_state.agent.chat(prompt, chat_history=chat_history)
                    response = result["response"]
                    intermediate_steps = result.get("intermediate_steps", [])
                    
                    # Display response
                    st.markdown(response)
                    
                    # Extract sources and tool info from tool calls
                    sources = []
                    tools_used = []
                    if intermediate_steps:
                        for step in intermediate_steps:
                            if isinstance(step, list):
                                for tool_call in step:
                                    if isinstance(tool_call, dict):
                                        tool_name = tool_call.get('name', '')
                                        tools_used.append(tool_name)
                    
                    # Parse sources from response text (search_notes includes them)
                    if 'search_notes' in tools_used:
                        # Look for "Sources from your notes:" section in response
                        if "**Sources from your notes:**" in response:
                            lines = response.split("**Sources from your notes:**")[1].split("\n")
                            for line in lines:
                                line = line.strip()
                                if line.startswith("- ") and line.endswith(".docx"):
                                    filename = line[2:]  # Remove "- "
                                    sources.append({"filename": filename, "tool": "search_notes"})
                        elif "Sources:" in response:
                            # Fallback: try to extract from [Sources: ...] format
                            import re
                            sources_match = re.search(r'\[Sources: ([^\]]+)\]', response)
                            if sources_match:
                                source_list = sources_match.group(1).split(',')
                                for source in source_list:
                                    source = source.strip()
                                    if source:
                                        sources.append({"filename": source, "tool": "search_notes"})
                    
                    if 'web_search' in tools_used and not sources:
                        sources.append({"filename": "Web search results", "tool": "web_search"})
                    
                    # Add assistant message to chat history
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": response,
                        "sources": sources,
                        "tools_used": tools_used
                    })
                    
                    # Show tool usage info if tools were used
                    if tools_used:
                        tool_names = {
                            'search_notes': '📚 Searched your notes',
                            'web_search': '🌐 Searched the web'
                        }
                        tool_display = [tool_names.get(t, t) for t in set(tools_used)]
                        st.caption(f"Used: {', '.join(tool_display)}")
                
                except Exception as e:
                    error_msg = f"Sorry, I encountered an error: {str(e)}"
                    st.error(error_msg)
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": error_msg
                    })


if __name__ == "__main__":
    main()

