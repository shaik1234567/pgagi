import os
import chromadb
from chromadb.utils import embedding_functions
from google import genai
from typing import List

class GeminiEmbeddingFunction(chromadb.EmbeddingFunction):
    def __init__(self, api_key: str):
        self.client = genai.Client(api_key=api_key)

    def __call__(self, input: List[str]) -> List[List[float]]:
        # This is a bit slow for large batches but works
        embeddings = []
        for text in input:
            result = self.client.models.embed_content(
                model="models/gemini-embedding-001",
                contents=text
            )
            embeddings.append(result.embeddings[0].values)
        return embeddings

class RAGService:
    def __init__(self, api_key: str, persist_directory: str = "data/chroma"):
        self.api_key = api_key
        self.embedding_fn = GeminiEmbeddingFunction(api_key=api_key)
        
        self.client = chromadb.PersistentClient(path=persist_directory)
        self.collection = self.client.get_or_create_collection(
            name="knowledge_base",
            embedding_function=self.embedding_fn
        )

    def ingest_documents(self, directory: str):
        if not os.path.exists(directory):
            return
        for filename in os.listdir(directory):
            if filename.endswith(".txt"):
                with open(os.path.join(directory, filename), 'r') as f:
                    content = f.read()
                    chunks = self._chunk_text(content)
                    ids = [f"{filename}_{i}" for i in range(len(chunks))]
                    metadatas = [{"source": filename} for _ in chunks]
                    self.collection.add(
                        documents=chunks,
                        ids=ids,
                        metadatas=metadatas
                    )

    def _chunk_text(self, text: str, chunk_size: int = 1000, overlap: int = 200) -> List[str]:
        chunks = []
        if not text:
            return chunks
        for i in range(0, len(text), chunk_size - overlap):
            chunks.append(text[i:i + chunk_size])
            if i + chunk_size >= len(text):
                break
        return chunks

    def query(self, query_text: str, n_results: int = 3) -> List[str]:
        results = self.collection.query(
            query_texts=[query_text],
            n_results=n_results
        )
        return results['documents'][0]
