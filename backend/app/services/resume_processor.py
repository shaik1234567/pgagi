import PyPDF2
import io
from google import genai
import os
import json
import re

class ResumeProcessor:
    def __init__(self, api_key: str):
        self.client = genai.Client(api_key=api_key)
        self.model_id = 'gemini-flash-latest'

    def extract_text(self, file_content: bytes, filename: str) -> str:
        if filename.endswith('.pdf'):
            pdf_reader = PyPDF2.PdfReader(io.BytesIO(file_content))
            text = ""
            for page in pdf_reader.pages:
                text += page.extract_text()
            return text
        else:
            return file_content.decode('utf-8')

    async def parse_resume(self, text: str) -> dict:
        prompt = f"""
        Extract the following information from the resume text provided below:
        1. Skills (as a list of strings)
        2. Experience level (Junior, Mid, Senior)
        3. Key Technologies (as a list of strings)
        4. Domain Exposure (e.g., Fintech, Healthcare, AI, etc.)

        Format the output as a JSON object.

        Resume Text:
        {text}
        """
        response = self.client.models.generate_content(
            model=self.model_id,
            contents=prompt,
        )
        
        content = response.text
        json_match = re.search(r'\{.*\}', content, re.DOTALL)
        if json_match:
            try:
                return json.loads(json_match.group(0))
            except json.JSONDecodeError:
                pass
        return {"skills": [], "experience_level": "Unknown", "technologies": [], "domain_exposure": []}
