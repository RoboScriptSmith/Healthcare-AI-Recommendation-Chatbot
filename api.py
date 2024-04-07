"""FastAPI REST server (v1.0.0) for Healthcare AI Recommendation Chatbot."""

from dataclasses import asdict
from typing import Optional
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from chatbot_core.knowledge_base import KnowledgeBase
from chatbot_core.service import HealthcareChatbotService
from config import load_settings


app = FastAPI(
    title="Healthcare AI Recommendation Chatbot API",
    version="1.0.0",
    description="Clinical-safety-aware symptom triage and health guidance API.",
)
_settings = load_settings()
_service: Optional[HealthcareChatbotService] = None
_kb = KnowledgeBase()


def get_service() -> HealthcareChatbotService:
    global _service
    if _service is None:
        _service = HealthcareChatbotService(settings=_settings)
    return _service


@app.get("/health")
def health_check():
    return {
        "status": "ok",
        "version": "1.0.0",
        "gemini_configured": _settings.has_api_key,
        "conditions_loaded": _kb.count,
    }


@app.get("/api/v1/conditions")
def list_conditions(specialty: str = ""):
    if specialty.strip():
        items = _kb.filter_by_specialty(specialty)
    else:
        items = [asdict(item) for sp in _kb.list_specialties() for item in _kb.filter_by_specialty(sp)]
        return {"count": len(items), "conditions": items}
    return {"count": len(items), "conditions": [asdict(item) for item in items]}



class TriageRequest(BaseModel):
    symptoms: str = Field(..., min_length=2, max_length=2500)


class ChatRequest(BaseModel):
    session_id: str = Field(default="default-session", min_length=1, max_length=128)
    message: str = Field(..., min_length=2, max_length=2500)


class FeedbackRequest(BaseModel):
    session_id: str = Field(..., min_length=1, max_length=128)
    helpful: bool
    comment: str = Field(default="", max_length=500)


@app.post("/api/v1/triage")
def run_triage(payload: TriageRequest):
    result = get_service().triage.assess(payload.symptoms)
    return asdict(result)


@app.post("/api/v1/chat")
def chat_endpoint(payload: ChatRequest):
    try:
        reply = get_service().ask(session_id=payload.session_id, user_query=payload.message)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return {
        "session_id": reply.session_id,
        "reply_text": reply.reply_text,
        "model_used": reply.model_used,
        "triage": asdict(reply.triage),
        "matched_conditions": [asdict(c) for c in reply.matched_conditions],
        "safety_notices": reply.safety_notices,
    }


@app.get("/api/v1/sessions/{session_id}")
def get_session(session_id: str):
    svc = get_service()
    history = svc.get_history(session_id)
    summary = svc.get_summary(session_id)
    return {
        "session_id": session_id,
        "summary": asdict(summary) if summary else None,
        "messages": [asdict(m) for m in history],
    }


@app.post("/api/v1/feedback")
def record_feedback(payload: FeedbackRequest):
    get_service().submit_feedback(
        session_id=payload.session_id,
        helpful=payload.helpful,
        comment=payload.comment,
    )
    return {"status": "recorded", "session_id": payload.session_id}
