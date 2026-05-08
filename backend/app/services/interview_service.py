from google import genai
import json
import uuid
from app.services.rag_service import RAGService
from app.db.database import SessionLocal, InterviewSession, Interaction
import datetime

class InterviewService:
    def __init__(self, api_key: str, rag_service: RAGService):
        self.client = genai.Client(api_key=api_key)
        self.rag_service = rag_service
        self.model_id = 'gemini-flash-latest'

    def start_session(self, candidate_data: dict, role: str) -> str:
        db = SessionLocal()
        session_id = str(uuid.uuid4())
        new_session = InterviewSession(
            id=session_id,
            candidate_name=candidate_data.get("name", "Unknown"),
            role=role,
            resume_skills=json.dumps(candidate_data.get("skills", [])),
            experience_level=candidate_data.get("experience_level", "Unknown")
        )
        db.add(new_session)
        db.commit()
        db.close()
        return session_id

    async def generate_question(self, session_id: str) -> str:
        db = SessionLocal()
        session = db.query(InterviewSession).filter(InterviewSession.id == session_id).first()
        if not session:
            db.close()
            return "Session not found."
        
        interactions = session.interactions
        
        # Context building
        context_query = f"Interview questions for {session.role} focusing on {session.resume_skills}"
        retrieved_context = self.rag_service.query(context_query)
        
        history = ""
        for inter in interactions:
            history += f"Q: {inter.question}\nA: {inter.answer}\n"
            
        prompt = f"""
        You are an expert technical interviewer for the role: {session.role}.
        The candidate has the following skills: {session.resume_skills} and is at a {session.experience_level} level.
        
        Use the following technical context to ground your question:
        {chr(10).join(retrieved_context)}
        
        Interview History:
        {history}
        
        Generate the next meaningful, challenging, yet fair technical question for the candidate.
        If this is the first question, start with a welcoming but technical question based on their resume.
        If they answered previous questions, the new question should build on them or move to a new relevant topic.
        
        Respond with ONLY the question text.
        """
        
        response = self.client.models.generate_content(
            model=self.model_id,
            contents=prompt,
        )
        
        question = response.text.strip()
        
        # Store the question (answer is pending)
        new_interaction = Interaction(session_id=session_id, question=question)
        db.add(new_interaction)
        db.commit()
        db.close()
        return question

    def submit_answer(self, session_id: str, answer: str):
        db = SessionLocal()
        # Find the latest interaction for this session that doesn't have an answer
        interaction = db.query(Interaction).filter(
            Interaction.session_id == session_id, 
            Interaction.answer == None
        ).order_by(Interaction.id.desc()).first()
        
        if interaction:
            interaction.answer = answer
            db.commit()
        db.close()

    def get_summary(self, session_id: str) -> dict:
        db = SessionLocal()
        session = db.query(InterviewSession).filter(InterviewSession.id == session_id).first()
        if not session:
            db.close()
            return {"error": "Session not found"}
        
        interactions = [{"question": i.question, "answer": i.answer} for i in session.interactions]
        
        # Simple analysis using Gemini
        analysis_prompt = f"""
        Analyze the following technical interview for the role of {session.role}:
        {json.dumps(interactions)}
        
        Provide:
        1. Overall performance rating (1-10)
        2. Strengths identified
        3. Areas for improvement
        4. Recommendation (Hire/No Hire)
        
        Format as a JSON object.
        """
        
        response = self.client.models.generate_content(
            model=self.model_id,
            contents=analysis_prompt,
        )
        
        try:
            # Simple cleanup for JSON
            import re
            json_match = re.search(r'\{.*\}', response.text, re.DOTALL)
            analysis = json.loads(json_match.group(0)) if json_match else {"analysis": response.text}
        except:
            analysis = {"analysis": response.text}
            
        db.close()
        return {
            "candidate_name": session.candidate_name,
            "role": session.role,
            "interactions": interactions,
            "analysis": analysis
        }
