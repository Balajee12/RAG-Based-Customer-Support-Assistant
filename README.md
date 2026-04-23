# RAG-Based Customer Support Assistant

A production-ready Retrieval-Augmented Generation (RAG) system that answers questions from uploaded PDF documents using LangGraph, ChromaDB, and Groq LLM.

## Tech Stack

- **Backend**: Flask + Waitress (Windows) / Gunicorn (Linux)
- **LLM**: Groq API (llama-3.1-8b-instant)
- **Embeddings**: sentence-transformers (all-MiniLM-L6-v2)
- **Vector Store**: ChromaDB
- **Workflow**: LangGraph
- **Frontend**: Vanilla HTML/CSS/JS

## Features

- PDF upload and indexing
- Semantic search with ChromaDB
- Graph-based workflow with LangGraph
- Intent-based routing (RAG / Greeting / Escalation)
- Human-in-the-Loop (HITL) escalation with ticket logging
- Production WSGI server (Waitress/Gunicorn)
- Security headers and request validation

## Local Setup

### 1. Clone the repository
```bash
git clone https://github.com/your-username/your-repo-name.git
cd your-repo-name
```

### 2. Create and activate virtual environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux / Mac
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure environment variables
```bash
cp .env.example .env
```
Edit `.env` and add your Groq API key:
```
GROQ_API_KEY=your_groq_api_key_here
FLASK_ENV=production
SECRET_KEY=your_random_secret_key_here
```
Get a free Groq API key at https://console.groq.com

### 5. Run the server

**Production (Windows):**
```bash
python app.py
```

**Development mode:**
```bash
set FLASK_ENV=development && python app.py
```

**Linux/Mac with Gunicorn:**
```bash
gunicorn wsgi:app --workers 2 --timeout 120 --bind 0.0.0.0:5000
```

### 6. Open in browser
```
http://localhost:5000
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Frontend UI |
| POST | `/api/upload` | Upload and index a PDF |
| POST | `/api/chat` | Send a message |
| POST | `/api/reset` | Reset session and vector store |
| GET | `/api/status` | Check if document is indexed |
| GET | `/health` | Health check |

## Project Structure

```
rag-project/
├── src/
│   ├── loader.py         # PDF text extraction
│   ├── chunker.py        # Text chunking
│   ├── embeddings.py     # ChromaDB storage
│   ├── retriever.py      # Semantic retrieval
│   ├── llm.py            # Groq API call
│   ├── router.py         # Intent detection
│   ├── hitl.py           # Escalation module
│   ├── graph.py          # LangGraph workflow
│   └── rag_pipeline.py   # Pipeline entry
├── templates/
│   └── index.html        # Frontend
├── data/                 # PDF storage
├── chroma_db/            # Vector store (auto-generated)
├── app.py                # Flask application
├── wsgi.py               # WSGI entry point
├── Procfile              # For Heroku/Render
├── requirements.txt
├── .env.example
└── README.md
```

## Deployment (Render)

1. Push code to GitHub
2. Go to https://render.com and create a new Web Service
3. Connect your GitHub repo
4. Set build command: `pip install -r requirements.txt`
5. Set start command: `gunicorn wsgi:app --workers 2 --timeout 120`
6. Add environment variables from `.env.example`
