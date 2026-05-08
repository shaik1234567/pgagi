import pytest
from fastapi.testclient import TestClient
from backend.app.main import app
from unittest.mock import patch, MagicMock

client = TestClient(app)

@patch('backend.app.main.resume_processor')
@patch('backend.app.main.interview_service')
def test_upload_resume(mock_interview, mock_resume):
    mock_resume.extract_text.return_value = "dummy text"
    
    # Mocking async parse_resume
    async def mock_parse(text):
        return {"skills": ["Python"]}
    mock_resume.parse_resume.side_effect = mock_parse
    
    mock_interview.start_session.return_value = "test-session-id"
    
    response = client.post(
        "/upload-resume",
        data={"role": "Backend Engineer"},
        files={"file": ("resume.txt", b"my resume content")}
    )
    
    assert response.status_code == 200
    assert response.json()["session_id"] == "test-session-id"

@patch('backend.app.main.interview_service')
def test_start_interview(mock_interview):
    # Mocking async generate_question
    async def mock_gen(sid):
        return "What is your name?"
    mock_interview.generate_question.side_effect = mock_gen
    
    response = client.get("/start-interview/test-session-id")
    assert response.status_code == 200
    assert response.json()["question"] == "What is your name?"

@patch('backend.app.main.interview_service')
def test_submit_answer(mock_interview):
    async def mock_gen(sid):
        return "Next question?"
    mock_interview.generate_question.side_effect = mock_gen
    
    response = client.post(
        "/submit-answer",
        json={"session_id": "test-session-id", "answer": "My name is Jules"}
    )
    assert response.status_code == 200
    assert response.json()["next_question"] == "Next question?"
    mock_interview.submit_answer.assert_called_with("test-session-id", "My name is Jules")
