"""Streamlit web application for the Healthcare AI Recommendation Chatbot."""

import uuid

from dotenv import load_dotenv
import streamlit as st

from chatbot_core.models import UrgencyLevel
from chatbot_core.service import HealthcareChatbotService
from config import load_settings

load_dotenv()


def get_service() -> HealthcareChatbotService:
    if "chatbot_service" not in st.session_state:
        st.session_state["chatbot_service"] = HealthcareChatbotService(settings=load_settings())
    return st.session_state["chatbot_service"]


def render_urgency_banner(urgency: UrgencyLevel, specialty: str) -> None:
    if urgency == UrgencyLevel.EMERGENCY:
        st.error(f"EMERGENCY TRIAGE — Suggested Care: {specialty}")
    elif urgency == UrgencyLevel.URGENT:
        st.warning(f"URGENT CARE RECOMMENDED — Suggested Specialty: {specialty}")
    else:
        st.info(f"Assessment Tier: {urgency.value.replace('_', ' ').title()} | Specialty: {specialty}")


def main() -> None:
    st.set_page_config(page_title="Healthcare AI Recommendation Chatbot", page_icon="🩺", layout="wide")
    st.title("Healthcare AI Recommendation Chatbot")
    st.caption("Educational symptom guidance, clinical red-flag triage, and specialty recommendations.")

    if "session_id" not in st.session_state:
        st.session_state["session_id"] = str(uuid.uuid4())[:8]

    service = get_service()
    with st.sidebar:
        st.subheader("Session Controls")
        st.caption(f"Mode: {'Gemini API' if service.settings.has_api_key else 'Offline Guidance Fallback'}")
        specialty_filter = st.selectbox("Browse Specialty", ["All"] + service.kb.list_specialties())
        if specialty_filter != "All":
            for item in service.kb.filter_by_specialty(specialty_filter):
                st.write(f"• {item.title}")
        if st.button("Clear Conversation"):
            service.store.clear_session(st.session_state["session_id"])
            st.rerun()
        summary = service.get_summary(st.session_state["session_id"])
        if summary:
            st.metric("Turns Logged", summary.message_count)
            st.download_button(
                "Export Transcript (JSON)",
                data=str([m.__dict__ for m in service.get_history(st.session_state["session_id"])]),
                file_name=f"chat_{st.session_state['session_id']}.json",
                mime="application/json",
            )
    for msg in service.get_history(st.session_state["session_id"]):
        with st.chat_message(msg.role):
            st.markdown(msg.content)

    user_query = st.chat_input("Describe your symptoms or ask a health question...")
    if user_query:
        try:
            reply = service.ask(st.session_state["session_id"], user_query)
            with st.chat_message("user"):
                st.write(user_query)
            with st.chat_message("assistant"):
                render_urgency_banner(reply.triage.urgency, reply.triage.recommended_specialty)
                st.markdown(reply.reply_text)
                col1, col2 = st.columns(2)
                with col1:
                    if st.button("Helpful", key=f"up_{len(service.get_history(st.session_state['session_id']))}"):
                        service.submit_feedback(st.session_state["session_id"], helpful=True)
                        st.toast("Feedback saved")
                with col2:
                    if st.button("Needs Improvement", key=f"down_{len(service.get_history(st.session_state['session_id']))}"):
                        service.submit_feedback(st.session_state["session_id"], helpful=False)
                        st.toast("Feedback saved")
                if reply.matched_conditions:
                    with st.expander("Matched Wellness Guidance"):
                        for cond in reply.matched_conditions:
                            st.markdown(f"**{cond.title}** ({cond.specialty})")
                            for step in cond.self_care_steps:
                                st.write(f"- {step}")
        except ValueError as exc:
            st.warning(str(exc))


if __name__ == "__main__":
    main()
