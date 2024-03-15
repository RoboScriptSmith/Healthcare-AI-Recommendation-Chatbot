"""Structured prompt builder combining clinical triage context and conversation history."""

from typing import Sequence

from chatbot_core.models import ChatMessage, ConditionMatch, TriageResult


SYSTEM_INSTRUCTION = (
    "You are a helpful, cautious Healthcare AI Recommendation Assistant. "
    "Provide clear, empathetic, evidence-aligned educational guidance and practical self-care steps. "
    "NEVER claim to diagnose conditions definitively and NEVER prescribe medication dosages. "
    "Always remind users to seek licensed medical evaluation when symptoms persist or worsen."
)


class MedicalPromptBuilder:
    """Builds context-enriched prompts for Gemini or fallback recommenders."""

    def __init__(self, max_history_turns: int = 8):
        self.max_history_turns = max(1, max_history_turns)

    def build_prompt(
        self,
        user_query: str,
        triage: TriageResult,
        conditions: Sequence[ConditionMatch],
        history: Sequence[ChatMessage] = (),
    ) -> str:
        sections = [
            f"[SYSTEM POLICY]\n{SYSTEM_INSTRUCTION}",
            (
                f"[TRIAGE CONTEXT]\n"
                f"- Urgency: {triage.urgency.value}\n"
                f"- Suggested Specialty: {triage.recommended_specialty}\n"
                f"- Rationale: {triage.rationale}"
            ),
        ]

        if conditions:
            kb_lines = []
            for item in conditions:
                steps = "; ".join(item.self_care_steps[:3])
                kb_lines.append(f"- {item.title} ({item.specialty}): {steps}")
            sections.append("[REFERENCE WELLNESS GUIDANCE]\n" + "\n".join(kb_lines))

        recent_history = list(history)[-self.max_history_turns :]
        if recent_history:
            hist_lines = [f"{msg.role.upper()}: {msg.content}" for msg in recent_history]
            sections.append("[RECENT CONVERSATION]\n" + "\n".join(hist_lines))

        sections.append(f"[USER QUESTION]\n{user_query.strip()}")
        sections.append(
            "[OUTPUT FORMAT]\n"
            "Respond concisely with: (1) Immediate guidance / urgency context, "
            "(2) Practical safe next steps, and (3) When to consult a doctor."
        )
        return "\n\n".join(sections)
