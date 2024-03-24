"""Streamlit web application for the Healthcare AI Recommendation Chatbot."""

import uuid

from dotenv import load_dotenv
import streamlit as st

from chatbot_core.service import HealthcareChatbotService
from config import load_settings

load_dotenv()


def get_service() -> HealthcareChatbotService:
    if "chatbot_service" not in st.session_state:
        st.session_state["chatbot_service"] = HealthcareChatbotService(settings=load_settings())
    return st.session_state["chatbot_service"]


def main() -> None:
    st.set_page_config(page_title="Healthcare AI Recommendation Chatbot", page_icon="🩺", layout="wide")
    st.title("Healthcare AI Recommendation Chatbot")
    st.caption("Educational symptom guidance and specialty recommendations — not a substitute for clinical care.")

    if "session_id" not in st.session_state:
        st.session_state["session_id"] = str(uuid.uuid4())[:8]

    service = get_service()
    user_query = st.chat_input("Describe your symptoms or ask a health question...")
    if user_query:
        try:
            reply = service.ask(st.session_state["session_id"], user_query)
            with st.chat_message("user"):
                st.write(user_query)
            with st.chat_message("assistant"):
                st.markdown(reply.reply_text)
        except ValueError as exc:
            st.warning(str(exc))


if __name__ == "__main__":
    main()
