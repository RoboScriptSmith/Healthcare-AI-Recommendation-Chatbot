"""Application configuration loaded safely from environment variables."""

from dataclasses import dataclass
import os


def _parse_bool(value: str, default: bool = True) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


@dataclass(frozen=True)
class AppSettings:
    """Immutable runtime settings for the Healthcare AI Chatbot."""

    gemini_api_key: str = ""
    gemini_model: str = "gemini-1.5-flash"
    temperature: float = 0.3
    max_history_turns: int = 8
    database_path: str = "./data/chatbot_history.db"
    app_env: str = "development"
    log_level: str = "INFO"
    triage_strict_mode: bool = True

    @property
    def has_api_key(self) -> bool:
        return bool(self.gemini_api_key and not self.gemini_api_key.startswith("your_"))


def load_settings() -> AppSettings:
    """Load application settings from environment variables with safe defaults."""
    raw_temp = os.getenv("GEMINI_TEMPERATURE", "0.3")
    raw_turns = os.getenv("MAX_HISTORY_TURNS", "8")
    try:
        temperature = max(0.0, min(1.0, float(raw_temp)))
    except ValueError:
        temperature = 0.3
    try:
        max_turns = max(1, min(30, int(raw_turns)))
    except ValueError:
        max_turns = 8

    return AppSettings(
        gemini_api_key=os.getenv("GEMINI_API_KEY", "").strip(),
        gemini_model=os.getenv("GEMINI_MODEL", "gemini-1.5-flash").strip() or "gemini-1.5-flash",
        temperature=temperature,
        max_history_turns=max_turns,
        database_path=os.getenv("DATABASE_PATH", "./data/chatbot_history.db").strip()
        or "./data/chatbot_history.db",
        app_env=os.getenv("APP_ENV", "development").strip() or "development",
        log_level=os.getenv("LOG_LEVEL", "INFO").strip().upper() or "INFO",
        triage_strict_mode=_parse_bool(os.getenv("TRIAGE_STRICT_MODE", "true"), default=True),
    )

__all__ = ["AppSettings", "load_settings"]
