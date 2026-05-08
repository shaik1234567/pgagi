# AI-Powered Candidate Screening System

This project is an AI-driven role-based candidate screening system. It simulates a technical interview by dynamically generating questions based on a candidate's resume, the selected job role, and a role-specific knowledge base using Retrieval-Augmented Generation (RAG).

## Architecture
- **Frontend**: Next.js (TypeScript, Tailwind CSS)
- **Backend**: FastAPI (Python)
- **AI/ML**: Google Gemini (1.5 Flash) for generation and embeddings
- **Vector Store**: ChromaDB
- **Database**: SQLite with SQLAlchemy

## System Flow
1. **Resume Processing**: Extracts text from PDF/Text resumes and parses skills/experience using Gemini.
2. **Context Construction**: Uses the role and resume data to query a role-specific knowledge base.
3. **RAG Pipeline**: Retrieves relevant technical chunks from the vector store to ground question generation.
4. **Interactive Interview**: Generates questions dynamically and maintains session state.
5. **Summary & Analysis**: Provides a full transcript and an AI-generated evaluation.

## Key Design Decisions
- **Modular Services**: Separate services for Resume Processing, RAG, and Interview Orchestration.
- **RAG Implementation**: Used Gemini embeddings to ensure compatibility with the generation model. Chunks of 1000 characters with 200 overlap were used for context preservation.
- **Persistence**: Used SQLite for session management to keep the demo lightweight yet functional.

## Setup Instructions

### Backend
1. Navigate to `backend/`: `cd backend`
2. Create a virtual environment: `python -m venv venv`
3. Activate it: `source venv/bin/activate`
4. Install dependencies: `pip install -r requirements.txt`
5. Set your Gemini API Key: `export GEMINI_API_KEY=your_key_here`
6. Start the server: `PYTHONPATH=.. uvicorn app.main:app --host 0.0.0.0 --port 8000`

### Frontend
1. Navigate to `frontend/`: `cd frontend`
2. Install dependencies: `npm install`
3. Start the development server: `npm run dev`
4. Open [http://localhost:3000](http://localhost:3000)

## Repository Structure
- `backend/app/`: FastAPI application code.
- `frontend/src/`: Next.js frontend code.
- `knowledge_base/`: Source text files for RAG ingestion.
- `data/`: Local storage for SQLite and ChromaDB.
EOF
