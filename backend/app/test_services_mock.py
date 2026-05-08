import unittest
from unittest.mock import MagicMock, patch
from backend.app.services.resume_processor import ResumeProcessor
from backend.app.services.rag_service import RAGService
import os
import asyncio

class TestServices(unittest.TestCase):
    @patch('google.genai.Client')
    def test_resume_processor_parse(self, mock_client_class):
        mock_client = mock_client_class.return_value
        mock_response = MagicMock()
        mock_response.text = '{"skills": ["Python", "FastAPI"], "experience_level": "Mid", "technologies": ["Docker"], "domain_exposure": ["Web"]}'
        
        mock_client.models.generate_content.return_value = mock_response
        
        processor = ResumeProcessor(api_key="dummy")
        # parse_resume is now a regular async wrapper around sync call or just sync.
        # Wait, I made it async in the code but called sync client.
        # Let's fix that in resume_processor.py to be consistent.
        
        result = asyncio.run(processor.parse_resume("I am a developer with Python and FastAPI skills."))
        
        self.assertEqual(result["skills"], ["Python", "FastAPI"])
        self.assertEqual(result["experience_level"], "Mid")

    @patch('chromadb.PersistentClient')
    @patch('chromadb.utils.embedding_functions.GoogleGenerativeAiEmbeddingFunction')
    def test_rag_service_query(self, mock_emb, mock_client):
        mock_collection = MagicMock()
        mock_client.return_value.get_or_create_collection.return_value = mock_collection
        mock_collection.query.return_value = {'documents': [["chunk1", "chunk2"]]}
        
        service = RAGService(api_key="dummy", persist_directory="data/test_chroma")
        results = service.query("What is ML?")
        
        self.assertEqual(len(results), 2)
        self.assertEqual(results[0], "chunk1")

if __name__ == '__main__':
    unittest.main()
