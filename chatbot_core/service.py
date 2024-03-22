"""End-to-end orchestration service for medical recommendations and triage."""

from typing import Optional

from config import AppSettings, load_settings
from chatbot_core.knowledge_base import KnowledgeBase
from chatbot_core.llm_client import GeminiMedicalClient
from chatbot_core.models import ChatbotReply
from chatbot_core.prompts import MedicalPromptBuilder
from chatbot_core.safety import SafetyGuardrails
from chatbot_core.storage import ChatHistoryStore
from chatbot_core.triage import SymptomTriageEngine


class HealthcareChatbotService:
    """Coordinates triage, knowledge retrieval, prompting, safety, and persistence."""

    def __init__(
        self,
        settings: Optional[AppSettings] = None,
        knowledge_base: Optional[KnowledgeBase] = None,
        triage_engine: Optional[SymptomTriageEngine] = None,
        store: Optional[ChatHistoryStore] = None,
        llm_client: Optional[GeminiMedicalClient] = None,
    ):
        self.settings = settings or load_settings()
        self.kb = knowledge_base or KnowledgeBase()
        self.triage = triage_engine or SymptomTriageEngine(strict_mode=self.settings.triage_strict_mode)
        self.prompts = MedicalPromptBuilder(max_history_turns=self.settings.max_history_turns)
        self.safety = SafetyGuardrails()
        self.store = store or ChatHistoryStore(db_path=self.settings.database_path)
        self.llm = llm_client or GeminiMedicalClient(
            api_key=self.settings.gemini_api_key,
            model_name=self.settings.gemini_model,
            temperature=self.settings.temperature,
        )

    def ask(self, session_id: str, user_query: str) -> ChatbotReply:
        """Process a user message through triage, KB search, LLM generation, and guardrails."""
        cleaned_query = self.safety.validate_query(user_query)
        triage_result = self.triage.assess(cleaned_query)
        matched_conditions = self.kb.search(cleaned_query, limit=3)
        history = self.store.get_messages(session_id, limit=self.settings.max_history_turns)

        prompt = self.prompts.build_prompt(
            user_query=cleaned_query,
            triage=triage_result,
            conditions=matched_conditions,
            history=history,
        )
        raw_reply, model_used = self.llm.generate(
            prompt=prompt,
            user_query=cleaned_query,
            triage=triage_result,
            conditions=matched_conditions,
        )
        safe_reply, notices = self.safety.apply_response_guards(raw_reply, triage_result)

        self.store.add_message(
            session_id=session_id,
            role="user",
            content=cleaned_query,
            urgency=triage_result.urgency.value,
        )
        self.store.add_message(
            session_id=session_id,
            role="assistant",
            content=safe_reply,
            urgency=triage_result.urgency.value,
        )

        return ChatbotReply(
            session_id=session_id,
            reply_text=safe_reply,
            triage=triage_result,
            matched_conditions=matched_conditions,
            model_used=model_used,
            safety_notices=notices,
        )


    def get_history(self, session_id: str, limit: int = 50):
        return self.store.get_messages(session_id=session_id, limit=limit)

    def submit_feedback(self, session_id: str, helpful: bool, comment: str = "") -> None:
        self.store.record_feedback(session_id=session_id, helpful=helpful, comment=comment)

    def get_summary(self, session_id: str):
        return self.store.get_session_summary(session_id=session_id)
