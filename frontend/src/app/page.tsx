"use client";

import { useState } from "react";

export default function Home() {
  const [file, setFile] = useState<File | null>(null);
  const [role, setRole] = useState("Backend Engineer");
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [currentQuestion, setCurrentQuestion] = useState("");
  const [answer, setAnswer] = useState("");
  const [interviewStarted, setInterviewStarted] = useState(false);
  const [summary, setSummary] = useState<any>(null);
  const [loading, setLoading] = useState(false);

  const handleUpload = async () => {
    if (!file) return;
    setLoading(true);
    const formData = new FormData();
    formData.append("file", file);
    formData.append("role", role);

    const res = await fetch("http://localhost:8000/upload-resume", {
      method: "POST",
      body: formData,
    });
    const data = await res.json();
    setSessionId(data.session_id);
    setLoading(false);
  };

  const startInterview = async () => {
    if (!sessionId) return;
    setLoading(true);
    const res = await fetch(`http://localhost:8000/start-interview/${sessionId}`);
    const data = await res.json();
    setCurrentQuestion(data.question);
    setInterviewStarted(true);
    setLoading(false);
  };

  const submitAnswer = async () => {
    if (!sessionId || !answer) return;
    setLoading(true);
    const res = await fetch("http://localhost:8000/submit-answer", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ session_id: sessionId, answer }),
    });
    const data = await res.json();
    setCurrentQuestion(data.next_question);
    setAnswer("");
    setLoading(false);
  };

  const finishInterview = async () => {
    if (!sessionId) return;
    setLoading(true);
    const res = await fetch(`http://localhost:8000/interview-summary/${sessionId}`);
    const data = await res.json();
    setSummary(data);
    setLoading(false);
  };

  if (summary) {
    return (
      <div className="min-h-screen bg-gray-100 p-8">
        <div className="max-w-4xl mx-auto bg-white rounded-lg shadow-md p-8">
          <h1 className="text-3xl font-bold mb-4">Interview Summary</h1>
          <div className="mb-6">
            <h2 className="text-xl font-semibold">Candidate: {summary.candidate_name}</h2>
            <p className="text-gray-600">Role: {summary.role}</p>
          </div>
          <div className="mb-6">
            <h2 className="text-xl font-semibold mb-2">Analysis</h2>
            <div className="bg-blue-50 p-4 rounded">
               <pre className="whitespace-pre-wrap">{JSON.stringify(summary.analysis, null, 2)}</pre>
            </div>
          </div>
          <div>
            <h2 className="text-xl font-semibold mb-2">Transcript</h2>
            {summary.interactions.map((i: any, idx: number) => (
              <div key={idx} className="mb-4 border-b pb-2">
                <p className="font-medium">Q: {i.question}</p>
                <p className="text-gray-700">A: {i.answer}</p>
              </div>
            ))}
          </div>
          <button 
            onClick={() => window.location.reload()}
            className="mt-6 bg-blue-600 text-white px-4 py-2 rounded"
          >
            Start New Session
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-100 flex flex-col items-center justify-center p-4">
      <div className="max-w-2xl w-full bg-white rounded-lg shadow-md p-8">
        <h1 className="text-3xl font-bold text-center mb-8 text-blue-600">AI Candidate Screener</h1>
        
        {!sessionId ? (
          <div className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-gray-700">Target Role</label>
              <select 
                value={role} 
                onChange={(e) => setRole(e.target.value)}
                className="mt-1 block w-full border border-gray-300 rounded-md shadow-sm p-2"
              >
                <option>Backend Engineer</option>
                <option>AI/ML Engineer</option>
                <option>Data Scientist</option>
              </select>
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700">Upload Resume (PDF or Text)</label>
              <input 
                type="file" 
                onChange={(e) => setFile(e.target.files?.[0] || null)}
                className="mt-1 block w-full text-sm text-gray-500"
              />
            </div>
            <button 
              onClick={handleUpload}
              disabled={!file || loading}
              className="w-full bg-blue-600 text-white py-2 rounded-md hover:bg-blue-700 disabled:opacity-50"
            >
              {loading ? "Processing..." : "Upload & Initialize"}
            </button>
          </div>
        ) : !interviewStarted ? (
          <div className="text-center space-y-4">
            <p className="text-green-600 font-medium">Resume processed successfully!</p>
            <button 
              onClick={startInterview}
              disabled={loading}
              className="w-full bg-green-600 text-white py-2 rounded-md hover:bg-green-700 disabled:opacity-50"
            >
              {loading ? "Loading Question..." : "Start Interview"}
            </button>
          </div>
        ) : (
          <div className="space-y-6">
            <div className="bg-gray-50 p-4 rounded-md border-l-4 border-blue-500">
              <h3 className="text-sm font-bold text-blue-700 uppercase tracking-wide">Question</h3>
              <p className="mt-2 text-lg text-gray-800">{currentQuestion}</p>
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700">Your Answer</label>
              <textarea 
                value={answer}
                onChange={(e) => setAnswer(e.target.value)}
                rows={4}
                className="mt-1 block w-full border border-gray-300 rounded-md shadow-sm p-2 text-black"
                placeholder="Type your answer here..."
              />
            </div>
            <div className="flex space-x-4">
              <button 
                onClick={submitAnswer}
                disabled={!answer || loading}
                className="flex-1 bg-blue-600 text-white py-2 rounded-md hover:bg-blue-700 disabled:opacity-50"
              >
                {loading ? "Submitting..." : "Submit Answer"}
              </button>
              <button 
                onClick={finishInterview}
                className="bg-gray-200 text-gray-700 px-4 py-2 rounded-md hover:bg-gray-300"
              >
                Finish & See Results
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
