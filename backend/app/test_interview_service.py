import unittest
from unittest.mock import MagicMock, patch
from backend.app.services.interview_service import InterviewService
from backend.app.db.database import init_db, SessionLocal, InterviewSession, Interaction, Base, engine
import os
import asyncio

class TestInterviewService(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Use a separate test database
        if os.path.exists("data/test_interview.db"):
            os.remove("data/test_interview.db")
        # Update engine for tests
        import backend.app.db.database as db_mod
        db_mod.engine = engine # Already set but just to be sure if I changed it
        init_db()

    @patch('google.genai.Client')
    @patch('backend.app.services.rag_service.RAGService')
    def test_interview_flow(self, mock_rag, mock_client_class):
        mock_client = mock_client_class.return_value
        mock_response = MagicMock()
        mock_response.text = "What is your favorite Python feature?"
        mock_client.models.generate_content.return_value = mock_response
        
        mock_rag.query.return_value = ["ML is cool", "FastAPI is fast"]
        
        service = InterviewService(api_key="dummy", rag_service=mock_rag)
        
        # Start session
        session_id = service.start_session({"name": "Jules", "skills": ["Python"]}, "Backend Engineer")
        self.assertIsNotNone(session_id)
        
        # Generate question
        question = asyncio.run(service.generate_question(session_id))
        self.assertEqual(question, "What is your favorite Python feature?")
        
        # Submit answer
        service.submit_answer(session_id, "I love decorators.")
        
        # Verify db
        db = SessionLocal()
        inter = db.query(Interaction).filter(Interaction.session_id == session_id).first()
        self.assertEqual(inter.answer, "I love decorators.")
        db.close()

if __name__ == '__main__':
    unittest.main()
