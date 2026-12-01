
import logging

import streamlit as st

from agent import ask_question


# --------------------------------------------------
# Page configuration
# --------------------------------------------------

st.set_page_config(
    page_title="Medium AI Assistant",
    page_icon="📚",
    layout="centered"
)


# --------------------------------------------------
# Application heading
# --------------------------------------------------

st.title("📚 Medium AI Assistant")

st.caption(
    "Your personal AI assistant powered by "
    "MCP, Ollama and Qwen 2.5"
)

st.markdown(
    "Ask questions about articles published on "
    "[my Medium profile]"
    "(https://medium.com/@minaxijoshi3101)."
)

st.divider()


# --------------------------------------------------
# Initialize conversation history
# --------------------------------------------------

if "messages" not in st.session_state:
    st.session_state.messages = []


# --------------------------------------------------
# Display previous messages
# --------------------------------------------------

for message in st.session_state.messages:

    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# --------------------------------------------------
# Chat input
# --------------------------------------------------

question = st.chat_input(
    "Ask something about my Medium articles..."
)


# --------------------------------------------------
# Process user question
# --------------------------------------------------

if question:

    # Display user question
    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):
        st.markdown(question)

    # Generate AI response
    with st.chat_message("assistant"):

        with st.spinner(
            "Searching Medium articles and generating an answer..."
        ):

            try:
                answer = ask_question(question)

            except Exception as exc:

                logging.exception(
                    "Unable to process the question"
                )

                answer = (
                    "Something went wrong while processing "
                    "your question.\n\n"
                    "Please verify that Ollama is running, "
                    "the Qwen model is available and the "
                    "Medium RSS feed is accessible.\n\n"
                    f"Technical details: {exc}"
                )

        st.markdown(answer)

    # Save assistant response
    st.session_state.messages.append({
        "role": "assistant",
        "content": answer
    })


# --------------------------------------------------
# Sidebar information
# --------------------------------------------------

with st.sidebar:

    st.subheader("About this project")

    st.write("**MCP Server:** Python")

    st.write("**MCP Client:** Python")

    st.write("**LLM Runtime:** Ollama")

    st.write("**Model:** Qwen 2.5 7B")

    st.write("**Data Source:** Medium RSS")

    st.write("**Frontend:** Streamlit")

    st.divider()

    if st.button("Clear conversation"):

        st.session_state.messages = []

        st.rerun()
