# Clinical Safety & Triage Boundaries

`Healthcare-AI-Recommendation-Chatbot` applies deterministic triage **before** calling any generative model.

## Triage Tiers

| Tier | Trigger Examples | Assistant Behavior |
|---|---|---|
| `emergency` | Chest pain, difficulty breathing, slurred speech, facial droop, severe bleeding, suicidal ideation | Displays immediate emergency escalation banner and 911/112 guidance |
| `urgent` | High/persistent fever, severe abdominal pain, blurred vision, blood in stool/vomit | Recommends same-day urgent care evaluation |
| `routine` | Migraine, heartburn, skin rash, sleep difficulties, joint strain | Suggests relevant specialty + structured self-care steps |
| `self_care` | General wellness, hydration, preventive habits | Provides educational wellness recommendations + medical disclaimer |

## Guardrails

1. **No Diagnosis or Prescribing**: The prompt policy and safety post-processor forbid definitive diagnosis or prescription drug dosing.
2. **Mandatory Disclaimer**: Assistant outputs always append a non-diagnostic medical disclaimer.
3. **Secret & PII Redaction**: Diagnostic logs mask email addresses, phone numbers, and API keys (`AIza...`).
