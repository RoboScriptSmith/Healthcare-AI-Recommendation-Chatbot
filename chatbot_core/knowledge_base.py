"""Curated medical guidance knowledge base loader and keyword matcher."""

import json
from pathlib import Path
from typing import Dict, List, Optional

from chatbot_core.models import ConditionMatch


DEFAULT_KB_PATH = Path(__file__).resolve().parent.parent / "data" / "medical_knowledge.json"


class KnowledgeBase:
    """Loads structured symptom/wellness entries and retrieves relevant matches."""

    def __init__(self, kb_path: Optional[Path] = None):
        self.kb_path = Path(kb_path) if kb_path else DEFAULT_KB_PATH
        self._conditions: List[Dict] = self._load_conditions()

    def _load_conditions(self) -> List[Dict]:
        if not self.kb_path.exists():
            raise FileNotFoundError(f"Medical knowledge base not found: {self.kb_path}")
        payload = json.loads(self.kb_path.read_text(encoding="utf-8"))
        conditions = payload.get("conditions", [])
        if not isinstance(conditions, list):
            raise ValueError("Invalid knowledge base format: 'conditions' must be a list")
        return conditions

    @property
    def count(self) -> int:
        return len(self._conditions)

    def search(self, query: str, limit: int = 3) -> List[ConditionMatch]:
        """Rank conditions by keyword and title overlap against a user query."""
        normalized = (query or "").strip().lower()
        if not normalized or limit <= 0:
            return []

        tokens = {tok.strip(".,!?;:") for tok in normalized.split() if len(tok.strip(".,!?;:")) >= 3}
        scored: List[ConditionMatch] = []

        for entry in self._conditions:
            keywords = [kw.lower() for kw in entry.get("keywords", [])]
            title = entry.get("title", "")
            score = 0.0
            for kw in keywords:
                if kw in normalized:
                    score += 2.0
                elif tokens and any(tok in kw for tok in tokens):
                    score += 0.75
            if any(tok in title.lower() for tok in tokens):
                score += 0.5

            if score > 0:
                scored.append(
                    ConditionMatch(
                        condition_id=entry["id"],
                        title=title,
                        specialty=entry.get("specialty", "General Practice"),
                        score=round(score, 2),
                        self_care_steps=list(entry.get("self_care", [])),
                        seek_care_when=list(entry.get("seek_care_when", [])),
                    )
                )

        scored.sort(key=lambda item: item.score, reverse=True)
        return scored[:limit]


    def get_by_id(self, condition_id: str) -> Optional[ConditionMatch]:
        """Retrieve a single condition entry by its identifier."""
        for entry in self._conditions:
            if entry.get("id") == condition_id:
                return ConditionMatch(
                    condition_id=entry["id"],
                    title=entry.get("title", ""),
                    specialty=entry.get("specialty", "General Practice"),
                    score=1.0,
                    self_care_steps=list(entry.get("self_care", [])),
                    seek_care_when=list(entry.get("seek_care_when", [])),
                )
        return None

    def list_specialties(self) -> List[str]:
        """Return sorted distinct medical specialties represented in the knowledge base."""
        return sorted({entry.get("specialty", "General Practice") for entry in self._conditions})

    def filter_by_specialty(self, specialty: str) -> List[ConditionMatch]:
        """Return all knowledge base entries matching a medical specialty."""
        target = (specialty or "").strip().lower()
        if not target:
            return []
        matches = []
        for entry in self._conditions:
            if entry.get("specialty", "").lower() == target:
                matches.append(
                    ConditionMatch(
                        condition_id=entry["id"],
                        title=entry.get("title", ""),
                        specialty=entry.get("specialty", "General Practice"),
                        score=1.0,
                        self_care_steps=list(entry.get("self_care", [])),
                        seek_care_when=list(entry.get("seek_care_when", [])),
                    )
                )
        return matches
