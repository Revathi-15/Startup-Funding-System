from fastapi import FastAPI
from pydantic import BaseModel
from typing import List, Optional
import re

app = FastAPI()

# -----------------------------
# MODELS
# -----------------------------
class IngestRequest(BaseModel):
    content: str

class QueryRequest(BaseModel):
    question: str
    context: Optional[str] = None

class Source(BaseModel):
    source: str
    page: int

class QueryResponse(BaseModel):
    answer: str
    sources: List[Source] = []

# -----------------------------
# HELPER: CLEAN SENTENCES
# -----------------------------
def extract_sentences(text: str):
    text = re.sub(r"\s+", " ", text)
    sentences = re.split(r"(?<=[.!?])\s+", text)
    return [s.strip() for s in sentences if len(s.strip()) > 60]

# -----------------------------
# INGEST: REAL DOCUMENT SUMMARY
# -----------------------------
@app.post("/ingest")
def ingest_document(req: IngestRequest):

    sentences = extract_sentences(req.content)

    if not sentences:
        return {"summary": "No meaningful content could be extracted from the document."}

    summary_points = []

    # Map sentences to structured roles
    for s in sentences:
        s_low = s.lower()

        if "objective" in s_low or "aim" in s_low:
            summary_points.append(f"Objective: {s}")
        elif "problem" in s_low or "challenge" in s_low:
            summary_points.append(f"Problem Addressed: {s}")
        elif "fund" in s_low or "capital" in s_low:
            summary_points.append(f"Funding Mechanism: {s}")
        elif "incubator" in s_low or "committee" in s_low:
            summary_points.append(f"System Design: {s}")
        elif "application" in s_low or "eligibility" in s_low:
            summary_points.append(f"Evaluation Process: {s}")
        elif "language" in s_low:
            summary_points.append(f"Language Support: {s}")
        elif "outcome" in s_low or "impact" in s_low:
            summary_points.append(f"Expected Outcomes: {s}")

        if len(summary_points) >= 10:
            break

    # Fallback: take distinct document sentences if mapping is sparse
    if len(summary_points) < 10:
        for s in sentences:
            if s not in summary_points:
                summary_points.append(f"Insight: {s}")
            if len(summary_points) >= 10:
                break

    return {
        "summary": "\n".join(
            f"{i+1}. {pt}" for i, pt in enumerate(summary_points[:10])
        )
    }

# -----------------------------
# QUERY: DOCUMENT-AWARE Q&A
# -----------------------------
@app.post("/query", response_model=QueryResponse)
def query_knowledge_base(req: QueryRequest):

    question = req.question.lower()
    context = req.context or ""

    sentences = extract_sentences(context)

    # Simple retrieval: return most relevant sentence
    for s in sentences:
        if any(word in s.lower() for word in question.split()):
            return QueryResponse(answer=s, sources=[])

    # Fallback
    return QueryResponse(
        answer="The document does not explicitly contain this information. Based on general policy understanding, such schemes aim to support early-stage startups and innovation.",
        sources=[]
    )
