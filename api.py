
from fastapi import FastAPI
from pydantic import BaseModel, Field
from agents import run_assistant

app = FastAPI(
    title="University Student AI Assistant",
    version="1.0.0",
    description="RAG-powered university student assistant"
)


class ChatRequest(BaseModel):
    question: str = Field(
        min_length=1,
        max_length=2000
    )


@app.get("/")
def root():
    return {
        "message": "University Student AI Assistant API is running"
    }


@app.get("/health")
def health():
    return {
        "status": "ok"
    }


@app.post("/chat")
def chat(request: ChatRequest):

    result = run_assistant(request.question)

    status = result.get(
        "evaluation_status",
        "insufficient_evidence"
    )

    evidence_found = bool(
        result.get(
            "evidence_found",
            status == "supported"
        )
    )

    return {
        "answer": result.get("answer", ""),
        "sources": result.get("sources", []),
        "evidence_found": evidence_found,
        "evaluation_status": status,
        "verification_reason": result.get(
            "verification_reason", ""
        )
    }
