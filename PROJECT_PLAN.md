# Career Coach Agent - Project Plan

## Project Overview
An AI-powered career coach that leverages RAG (Retrieval-Augmented Generation) to provide personalized advice based on your self-help book notes. The agent uses OpenAI models, LangChain, vector databases, and tool-calling capabilities.

## Tech Stack

### Core Technologies
- **Language**: Python 3.10+
- **LLM Framework**: LangChain
- **LLM Provider**: OpenAI (GPT-4 or GPT-3.5-turbo)
- **Vector Database**: ChromaDB (local, easy setup) or Pinecone (cloud, scalable)
- **UI Framework**: Streamlit (simple, intuitive, non-technical friendly)
- **Embeddings**: OpenAI text-embedding-3-small or text-embedding-ada-002

### Additional Libraries
- **File Processing**: PyPDF2, python-docx, markdown
- **Environment**: python-dotenv
- **HTTP Requests**: requests (for tool-calling)
- **Data Handling**: pandas (optional, for data processing)

## Project Structure

```
career-coach-agent/
├── README.md
├── requirements.txt
├── .env.example
├── .gitignore
├── PROJECT_PLAN.md
├── config/
│   └── settings.py
├── data/
│   └── notes/              # Place your book notes here
│       ├── book1.txt
│       ├── book2.md
│       └── ...
├── src/
│   ├── __init__.py
│   ├── ingestion/
│   │   ├── __init__.py
│   │   ├── document_loader.py    # Load various file formats
│   │   ├── text_splitter.py      # Chunk documents
│   │   └── vector_store.py       # Initialize and populate vector DB
│   ├── agent/
│   │   ├── __init__.py
│   │   ├── rag_chain.py          # RAG pipeline
│   │   ├── agent.py              # Main agent with tool-calling
│   │   └── tools.py              # Custom tools (web search, etc.)
│   ├── utils/
│   │   ├── __init__.py
│   │   └── helpers.py            # Utility functions
│   └── ui/
│       └── streamlit_app.py      # Streamlit UI
├── tests/
│   └── (test files)
└── docs/
    └── SETUP.md
```

## Features & Components

### 1. Data Ingestion Pipeline
- **Document Loader**: Support multiple formats (TXT, MD, PDF, DOCX)
- **Text Chunking**: Split documents into semantic chunks (overlap for context)
- **Embedding Generation**: Convert chunks to embeddings using OpenAI
- **Vector Storage**: Store embeddings in ChromaDB with metadata (book title, chapter, etc.)

### 2. RAG (Retrieval-Augmented Generation) System
- **Query Processing**: Convert user questions to embeddings
- **Similarity Search**: Retrieve top-k relevant chunks from vector DB
- **Context Assembly**: Combine retrieved chunks with user query
- **Response Generation**: Use LangChain to generate contextual responses

### 3. Agent with Tool-Calling
- **Base Agent**: LangChain agent with OpenAI function calling
- **Custom Tools**:
  - Web Search (for current information)
  - Note Search (RAG-based retrieval)
  - Calendar/Reminder (optional, basic implementation)
  - File Operations (read/write notes)

### 4. User Interface (Streamlit)
- **Chat Interface**: Clean, conversational UI
- **Note Upload**: Drag-and-drop or file picker for adding notes
- **Settings**: API key configuration, model selection
- **Chat History**: Persistent conversation history
- **Source Citations**: Show which notes/chunks influenced the response

## Implementation Phases

### Phase 1: Project Setup & Infrastructure ✅
1. Initialize project structure
2. Set up virtual environment
3. Create requirements.txt
4. Set up configuration management
5. Create .env.example and .gitignore

### Phase 2: Data Ingestion System
1. Implement document loaders (TXT, MD, PDF)
2. Create text chunking strategy
3. Set up ChromaDB
4. Implement embedding and storage pipeline
5. Test with sample notes

### Phase 3: RAG Pipeline
1. Implement query embedding
2. Create retrieval system
3. Build LangChain RAG chain
4. Test retrieval quality
5. Add response generation with citations

### Phase 4: Agent with Tool-Calling
1. Define custom tools (web search, note search)
2. Create LangChain agent with tools
3. Implement tool execution logic
4. Test tool-calling functionality

### Phase 5: User Interface
1. Set up Streamlit app structure
2. Create chat interface
3. Add note upload functionality
4. Implement settings page
5. Add source citations display
6. Style and polish UI

### Phase 6: Testing & Documentation
1. Write unit tests for core functions
2. Test end-to-end workflows
3. Create comprehensive README
4. Add usage examples
5. Document API and configuration

### Phase 7: Polish & Deployment
1. Error handling and edge cases
2. Performance optimization
3. Add logging
4. Create deployment guide
5. Prepare for GitHub

## Key Design Decisions

### Vector Database Choice: ChromaDB
- **Pros**: Local, no API keys needed, easy setup, persistent storage
- **Cons**: Less scalable than cloud solutions
- **Alternative**: Pinecone (if cloud deployment needed)

### Chunking Strategy
- **Method**: RecursiveCharacterTextSplitter with overlap
- **Chunk Size**: 1000 characters (adjustable)
- **Overlap**: 200 characters
- **Metadata**: Include book title, chapter, page number if available

### Retrieval Strategy
- **Method**: Similarity search with MMR (Maximal Marginal Relevance) for diversity
- **Top K**: 3-5 chunks per query
- **Re-ranking**: Optional, can add later

### Agent Architecture
- **Type**: LangChain ReAct agent with OpenAI function calling
- **Tools**: Web search, note retrieval, basic file ops
- **Memory**: Conversation buffer memory

## Configuration

### Environment Variables (.env)
```
OPENAI_API_KEY=your_key_here
CHROMA_DB_PATH=./chroma_db
EMBEDDING_MODEL=text-embedding-3-small
LLM_MODEL=gpt-4-turbo-preview
TEMPERATURE=0.7
MAX_TOKENS=1000
```

## Success Metrics

1. **Functionality**: Agent successfully retrieves and uses notes in responses
2. **Accuracy**: Responses are relevant and cite correct sources
3. **Usability**: Non-technical user can upload notes and chat without issues
4. **Tool-Calling**: Agent correctly uses tools when appropriate
5. **Performance**: Response time < 5 seconds for typical queries

## Future Enhancements (Post-MVP)

1. Support for more file formats (epub, web scraping)
2. Advanced chunking strategies (semantic chunking)
3. Multi-modal support (images, diagrams)
4. User authentication and multi-user support
5. Analytics dashboard (most used notes, topics)
6. Export conversations
7. Integration with calendar/email APIs
8. Fine-tuning on user's writing style

## Getting Started Checklist

- [x] Set up project structure
- [ ] Set up Python environment
- [ ] Install dependencies
- [ ] Get OpenAI API key
- [ ] Prepare sample notes (2-3 book notes)
- [ ] Run ingestion pipeline
- [ ] Test RAG queries
- [ ] Launch Streamlit UI
- [ ] Test end-to-end workflow

---

## Next Steps

We'll work through each phase systematically, ensuring each component is fully functional before moving to the next.






