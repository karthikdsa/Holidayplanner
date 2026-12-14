import streamlit as st
from utils.llm_agent import answer


def render(traveler, days, diet):
    st.subheader("AI Tour Guide Chat")
    key = st.text_input("OpenAI API key (optional)", type="password",
                        help="When enabled, recent messages, filters and saved stops go to OpenAI. API charges may apply.").strip()
    st.caption("OpenAI enabled · local backup" if key else "Local guide · no key needed")
    history = st.session_state.setdefault("history", [])
    if history:
        with st.container(height=280):
            for message in history:
                with st.chat_message(message["role"]):
                    st.markdown(message["content"])
        if st.button("Clear conversation"):
            history.clear()
            st.rerun()
    buttons = st.columns(2)
    question = None
    for i, label in enumerate(["Plan my trip", "Zoo vs. Safari", "Free stops", "Rainy day"]):
        if buttons[i % 2].button(label, width="stretch"):
            question = label
    typed = st.chat_input("Ask about San Diego…", max_chars=1500)
    if typed or question:
        history.append({"role": "user", "content": typed or question})
        with st.spinner("Finding ideas…"):
            reply = answer(history, key, traveler, days, diet, st.session_state.plan)
        history.append({"role": "assistant", "content": reply})
        st.rerun()
