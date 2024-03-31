# REST API Reference

Start the API server:

```bash
uvicorn api:app --host 0.0.0.0 --port 8000 --reload
```

## Endpoints

### `GET /health`
Returns service status, Gemini configuration status, and loaded condition count.

### `GET /api/v1/conditions?specialty=Neurology`
Lists curated guidance entries, optionally filtered by medical specialty.

### `POST /api/v1/triage`
Runs deterministic urgency and specialty classification.

```json
{
  "symptoms": "high fever and stiff neck"
}
```

### `POST /api/v1/chat`
Processes a full conversational turn, stores history, and applies safety guardrails.

```json
{
  "session_id": "patient-101",
  "message": "I have mild heartburn after dinner"
}
```

### `GET /api/v1/sessions/{session_id}` & `POST /api/v1/feedback`
Fetches persisted conversation history/summary or records user helpfulness ratings.
