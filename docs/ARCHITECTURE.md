# Architecture Overview

```
User Query (Streamlit / FastAPI / CLI)
   │
   ▼
SafetyGuardrails.validate_query()
   │
   ▼
SymptomTriageEngine.assess()  ──► UrgencyLevel (emergency / urgent / routine / self_care)
   │
   ▼
KnowledgeBase.search()        ──► Curated wellness steps & specialty matches
   │
   ▼
MedicalPromptBuilder          ──► Context + bounded history + safety policy
   │
   ▼
GeminiMedicalClient           ──► Gemini model or deterministic offline fallback
   │
   ▼
SafetyGuardrails.apply_response_guards() + ChatHistoryStore (SQLite)
```

## Module Responsibilities

- `config.py`: Typed environment configuration without hardcoded credentials.
- `chatbot_core/triage.py`: Deterministic clinical red-flag detector and specialty router.
- `chatbot_core/knowledge_base.py`: Searchable JSON wellness guidance store (`data/medical_knowledge.json`).
- `chatbot_core/safety.py`: Prescription/dosage refusal guard, emergency banners, and PII/key redaction.
- `chatbot_core/storage.py`: SQLite persistence for sessions, turn history, and user helpfulness feedback.
- `chatbot_core/service.py`: Main orchestration service consumed by `chatbot.py`, `api.py`, and `cli.py`.
