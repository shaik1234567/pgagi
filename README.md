# AI-Powered Candidate Screening System (PGAGI)

This project is an AI-driven role-based candidate screening system. It simulates a structured technical interview where questions are dynamically generated based on a candidate's resume, the selected job role, and a role-specific knowledge base (RAG).

## 🚀 Key Features
- **Dynamic Question Generation**: Questions are not hardcoded but generated in real-time based on the resume and role.
- **RAG Integration**: Uses a role-specific knowledge base to ensure questions are grounded in technical accuracy.
- **Resume Analysis**: Automatically extracts skills, experience level, and domain expertise from PDF/Text resumes.
- **Interactive Session**: Maintains conversation history for a natural interview flow.
- **Final Evaluation**: Provides an AI-generated performance summary and hire/no-hire recommendation.

## 🏗️ System Architecture

### Frontend
- **Framework**: Next.js (TypeScript)
- **Styling**: Tailwind CSS
- **State Management**: React Hooks (useState/useEffect) for managing the interview flow.

### Backend
- **Framework**: FastAPI (Python)
- **AI/ML SDK**: `google-genai` for Gemini 2.0 Flash (and Flash Latest)
- **Vector Database**: ChromaDB for efficient retrieval of technical concepts.
- **Database**: SQLite with SQLAlchemy for persisting interview sessions and transcripts.

## 🧠 AI/ML & RAG Implementation
1. **Knowledge Ingestion**: On startup, technical documents from `knowledge_base/` are chunked (1000 chars, 200 overlap) and embedded using `models/gemini-embedding-001`.
2. **Contextual Retrieval**: For every question, the system generates a query based on the candidate's skills and the job role, retrieving the most relevant technical concepts.
3. **Grounded Generation**: Gemini uses the retrieved context + candidate profile + interview history to craft the next question.

## 🛠️ Setup Instructions

### 1. Prerequisites
- Python 3.9+
- Node.js 18+
- Google Gemini API Key

### 2. Backend Setup
```bash
cd backend
python -m venv venv
# Windows:
.\venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

pip install -r requirements.txt

# Create a .env file
echo "GEMINI_API_KEY=your_key_here" > .env

# Start server
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
```

### 3. Frontend Setup
```bash
cd frontend
npm install
npm run dev
```
Open [http://localhost:3000](http://localhost:3000)

## 📁 Project Structure
- `backend/app/services/`: Core logic for RAG, Resume Parsing, and Interview Orchestration.
- `backend/app/db/`: Database models and connection setup.
- `frontend/src/app/`: Next.js pages and UI components.
- `knowledge_base/`: Source text files used for the RAG pipeline.
- `data/`: Local storage for the vector store and SQLite database.

EOF
