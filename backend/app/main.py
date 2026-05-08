from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import os
from dotenv import load_dotenv

from app.services.resume_processor import ResumeProcessor
from app.services.rag_service import RAGService
from app.services.interview_service import InterviewService
from app.db.database import init_db

load_dotenv()

app = FastAPI(title="AI Candidate Screening System")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

API_KEY = os.getenv("GEMINI_API_KEY")

# Check if we should initialize services
if API_KEY and API_KEY != "REPLACE_WITH_YOUR_KEY":
    resume_processor = ResumeProcessor(api_key=API_KEY)
    rag_service = RAGService(api_key=API_KEY)
    interview_service = InterviewService(api_key=API_KEY, rag_service=rag_service)
else:
    resume_processor = None
    rag_service = None
    interview_service = None

@app.on_event("startup")
def startup():
    init_db()
    # Ingest docs if collection is empty
    if rag_service and not rag_service.collection.count():
        kb_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "knowledge_base"))
        rag_service.ingest_documents(kb_path)

class AnswerRequest(BaseModel):
    session_id: str
    answer: str

@app.get("/")
async def root():
    return {"message": "AI Candidate Screening API is running"}

@app.post("/upload-resume")
async def upload_resume(role: str = Form(...), file: UploadFile = File(...)):
    if not resume_processor:
         raise HTTPException(status_code=500, detail="Gemini API Key not configured")
    content = await file.read()
    text = resume_processor.extract_text(content, file.filename)
    parsed_data = await resume_processor.parse_resume(text)
    
    session_id = interview_service.start_session(parsed_data, role)
    
    return {
        "session_id": session_id,
        "parsed_data": parsed_data,
        "role": role
    }

@app.get("/start-interview/{session_id}")
async def start_interview(session_id: str):
    if not interview_service:
         raise HTTPException(status_code=500, detail="Gemini API Key not configured")
    question = await interview_service.generate_question(session_id)
    return {"question": question}

@app.post("/submit-answer")
async def submit_answer(request: AnswerRequest):
    if not interview_service:
         raise HTTPException(status_code=500, detail="Gemini API Key not configured")
    interview_service.submit_answer(request.session_id, request.answer)
    # Generate next question
    next_question = await interview_service.generate_question(request.session_id)
    return {"next_question": next_question}

@app.get("/interview-summary/{session_id}")
async def get_summary(session_id: str):
    if not interview_service:
         raise HTTPException(status_code=500, detail="Gemini API Key not configured")
    summary = interview_service.get_summary(session_id)
    return summary

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
