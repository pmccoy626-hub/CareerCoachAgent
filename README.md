# Career Coach Agent

An AI-powered career coach that leverages RAG (Retrieval-Augmented Generation) to provide personalized advice based on your self-help book notes.

## Features

- 🤖 **AI-Powered Conversations**: Chat with an AI agent powered by OpenAI's GPT models
- 📚 **RAG System**: Retrieves relevant information from your personal book notes
- 🔧 **Tool-Calling**: Agent can use tools like web search and note retrieval
- 💬 **Simple UI**: Intuitive Streamlit interface for non-technical users
- 📝 **Multi-Format Support**: Upload notes in TXT, MD, PDF, or DOCX formats

## Tech Stack

- **Python 3.10+**
- **LangChain** - LLM framework
- **OpenAI** - LLM provider
- **ChromaDB** - Vector database for embeddings
- **Streamlit** - Web UI

## Setup Instructions

### 1. Clone the Repository
```bash
git clone <your-repo-url>
cd career-coach-agent
```

### 2. Create Virtual Environment
```bash
python -m venv venv
```

### 3. Activate Virtual Environment

**Windows:**
```bash
venv\Scripts\activate
```

**Mac/Linux:**
```bash
source venv/bin/activate
```

### 4. Install Dependencies
```bash
pip install -r requirements.txt
```

### 5. Configure Environment Variables

Copy the example environment file:
```bash
copy .env.example .env
```

Edit `.env` and add your API keys:
```
OPENAI_API_KEY=your_actual_api_key_here
TAVILY_API_KEY=your_tavily_api_key_here  # Optional, for web search
```

### 6. Ingest Your Notes (Optional - can also do via UI)

Before using the app, you can ingest notes via command line:
```bash
python -m src.ingestion.ingest
```

Or upload notes directly through the UI.

### 7. Run the Application

```bash
streamlit run src/ui/streamlit_app.py
```

The app will open in your browser at `http://localhost:8501`

## Usage

1. **Start the App**: Run `streamlit run src/ui/streamlit_app.py`
2. **Upload Notes**: Use the sidebar to upload your book notes (TXT, MD, PDF, DOCX)
3. **Chat**: Ask questions in the chat interface
4. **View Sources**: See which tools were used and sources cited in responses

### Accessing from Your Phone (Same WiFi)

To access the app from your phone on the same WiFi network:
```bash
streamlit run src/ui/streamlit_app.py --server.address 0.0.0.0
```

Then access it using your computer's IP address: `http://YOUR_IP:8501`

## Project Structure

```
career-coach-agent/
├── src/              # Source code
│   ├── ingestion/    # Document processing
│   ├── agent/        # AI agent logic
│   ├── utils/        # Utilities
│   └── ui/           # Streamlit UI
├── data/             # Data files
│   └── notes/        # Your book notes
├── config/           # Configuration
└── tests/            # Tests
```

## Development

See [PROJECT_PLAN.md](PROJECT_PLAN.md) for detailed implementation plan.

## License

MIT

## Contributing

This is a personal project, but suggestions and feedback are welcome!

