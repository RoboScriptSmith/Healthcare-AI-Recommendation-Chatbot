# Healthcare AI Recommendation Chatbot

A modular, safety-first **Healthcare AI Recommendation Chatbot** combining deterministic clinical red-flag triage, a curated wellness knowledge base, Gemini-powered recommendation generation (with offline deterministic fallback), SQLite session persistence, and both **Streamlit** and **FastAPI** interfaces.

> **Medical Disclaimer:** This software provides general health education and non-diagnostic recommendations only. It is not a medical device and must not be used for diagnosis or emergencies.

## Key Features

- **Deterministic Symptom Triage (`chatbot_core/triage.py`)**: Identifies emergency red flags (e.g., chest pain, severe breathing difficulty, stroke indicators), urgent patterns, and routine specialty routing before LLM generation.
- **Safety Guardrails (`chatbot_core/safety.py`)**: Attaches emergency escalation banners, strips medication dosage directives, enforces non-diagnostic disclaimers, and redacts emails/API keys from logs.
- **Curated Knowledge Base (`data/medical_knowledge.json`)**: Structured wellness guidance, self-care recommendations, and "when to see a doctor" thresholds across 9 common condition categories.
- **Multi-Surface Interfaces**:
  - **Streamlit Web UI** (`chatbot.py`)
  - **FastAPI REST API** (`api.py`)
  - **CLI Runner** (`cli.py`)
- **Graceful Offline Fallback (`chatbot_core/llm_client.py`)**: Works cleanly with `GEMINI_API_KEY` or falls back to structured triage + knowledge-base guidance when offline.

## Quick Start

```bash
pip install -r requirements.txt
cp .env.example .env
# Add your GEMINI_API_KEY in .env (optional; offline guidance fallback works out of the box)
```

### Run Streamlit UI
```bash
streamlit run chatbot.py
```

### Run FastAPI Service
```bash
uvicorn api:app --reload
```

### Run CLI
```bash
python cli.py --query "I have a sore throat and mild cough"
```

### Run Tests
```bash
python -m unittest discover -s tests -v
```

## Project Structure

```
Healthcare-AI-Recommendation-Chatbot/
├── api.py                        # FastAPI REST endpoints
├── chatbot.py                    # Streamlit chat interface
├── cli.py                        # Terminal symptom & chat CLI
├── config.py                     # Typed environment settings loader
├── chatbot_core/
│   ├── knowledge_base.py         # JSON wellness search & specialty lookup
│   ├── llm_client.py             # Gemini adapter + offline fallback
│   ├── models.py                 # UrgencyLevel, TriageResult, ChatbotReply
│   ├── prompts.py                # Context-enriched medical prompt builder
│   ├── safety.py                 # Input checks, dosage guard, PII redaction
│   ├── service.py                # End-to-end orchestration pipeline
│   ├── storage.py                # SQLite session & feedback repository
│   └── triage.py                 # Deterministic red-flag symptom classifier
├── data/
│   └── medical_knowledge.json    # Curated symptom & specialty reference set
├── docs/
│   ├── API.md
│   ├── ARCHITECTURE.md
│   └── SAFETY_AND_TRIAGE.md
├── tests/                        # Unit & API TestClient test suite
├── Dockerfile
└── .github/workflows/ci.yml
```

---
Release Version: `1.0.0`
