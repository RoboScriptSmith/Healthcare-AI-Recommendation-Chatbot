"""Command-line utility for symptom triage checks and chatbot testing."""

import argparse
import json

from chatbot_core.service import HealthcareChatbotService
from config import load_settings


def main() -> None:
    parser = argparse.ArgumentParser(description="Healthcare AI Recommendation Chatbot CLI")
    parser.add_argument("--query", type=str, help="Run a single symptom check or health question")
    parser.add_argument("--session", type=str, default="cli-session", help="Session identifier")
    parser.add_argument("--json", action="store_true", help="Print output as structured JSON")
    args = parser.parse_args()

    service = HealthcareChatbotService(settings=load_settings())
    if args.query:
        reply = service.ask(session_id=args.session, user_query=args.query)
        if args.json:
            print(
                json.dumps(
                    {
                        "urgency": reply.triage.urgency.value,
                        "specialty": reply.triage.recommended_specialty,
                        "model_used": reply.model_used,
                        "reply_text": reply.reply_text,
                    },
                    indent=2,
                )
            )
        else:
            print(f"[{reply.triage.urgency.value.upper()}] {reply.triage.recommended_specialty}")
            print(reply.reply_text)
        return

    print("Healthcare AI Recommendation Chatbot CLI (type 'exit' to quit)")
    while True:
        user_input = input("You> ").strip()
        if user_input.lower() in {"exit", "quit"}:
            break
        if not user_input:
            continue
        reply = service.ask(session_id=args.session, user_query=user_input)
        print(f"\n[{reply.triage.urgency.value.upper()} | {reply.triage.recommended_specialty}]")
        print(reply.reply_text)
        print()


if __name__ == "__main__":
    main()
