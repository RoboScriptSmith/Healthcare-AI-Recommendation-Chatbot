# Changelog

## [1.0.0] - 2024-04-07

### Added
- Modular `chatbot_core` architecture with deterministic symptom triage, curated medical knowledge base, prompt builder, safety guardrails, SQLite storage, and Gemini client with offline fallback.
- Environment-based configuration (`config.py`, `.env.example`) removing hardcoded API credentials.
- Streamlit web interface (`chatbot.py`) with urgency alerts, sidebar specialty browsing, transcript export, and helpfulness feedback.
- FastAPI service (`api.py`) with `/health`, `/api/v1/triage`, `/api/v1/chat`, `/api/v1/conditions`, `/api/v1/sessions/{session_id}`, and `/api/v1/feedback`.
- CLI utility (`cli.py`), Docker setup, GitHub Actions CI workflow, documentation (`docs/`), and `unittest` suite (`tests/`).
