"""FastAPI REST server for Healthcare AI Recommendation Chatbot."""

from dataclasses import asdict
from typing import Optional
from fastapi import FastAPI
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
