import os
import streamlit as st
from google import genai
from google.genai import types

# -------------------------------
# 1. Page Configuration
# -------------------------------

st.set_page_config(
    page_title="My AI Chat Assistant",
    page_icon="🤖",
    layout="centered"
)

st.title("🤖 My AI Chat Assistant")
st.caption("Powered by Google Gemini")

# -------------------------------
# 2. Custom Instructions
# -------------------------------

st.sidebar.header("Settings")

instruction = st.sidebar.text_area(
    "Custom Instructions",
    value="You are a helpful AI assistant. Give clear and simple answers."
)

# -------------------------------
# 3. Initialize Chat History
# -------------------------------

if "messages" not in st.session_state:
    st.session_state.messages = []

# -------------------------------
# 4. Clear Chat
# -------------------------------

if st.sidebar.button("Clear Chat"):
    st.session_state.messages = []
    st.rerun()

# -------------------------------
# 5. Gemini API Connection
# -------------------------------

try:
    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError("GEMINI_API_KEY is missing.")

    client = genai.Client(api_key=api_key)

except Exception as e:
    st.error(f"API connection failed: {e}")
    st.stop()

# -------------------------------
# 6. Display Chat History
# -------------------------------

for message in st.session_state.messages:

    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# -------------------------------
# 7. User Input
# -------------------------------

prompt = st.chat_input("Ask me anything...")

if prompt:

    # Display user message
    st.session_state.messages.append({
        "role": "user",
        "content": prompt
    })

    with st.chat_message("user"):
        st.markdown(prompt)

    # -------------------------------
    # 8. Prepare Conversation History
    # -------------------------------

    history = [
        types.Content(
            role="user" if message["role"] == "user" else "model",
            parts=[
                types.Part.from_text(text=message["content"])
            ]
        )
        for message in st.session_state.messages
    ]

    # -------------------------------
    # 9. Generate AI Response
    # -------------------------------

    try:

        with st.chat_message("assistant"):

            with st.spinner("Thinking..."):

                response = client.models.generate_content(
                    model="gemini-3.5-flash-lite",
                    contents=history,
                    config=types.GenerateContentConfig(
                        system_instruction=instruction,
                        max_output_tokens=500
                    )
                )

                answer = response.text

                if not answer:
                    answer = "Sorry, I couldn't generate a response. Please try again."

                st.markdown(answer)

        # Save assistant response
        st.session_state.messages.append({
            "role": "assistant",
            "content": answer
        })

    except Exception as e:

        st.error(f"Something went wrong: {e}")