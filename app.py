import streamlit as st
from google import genai
from google.genai import types

# Page configuration
st.set_page_config(
    page_title="My AI Chat Assistant",
    page_icon="🤖"
)

st.title("🤖 My AI Chat Assistant")
st.caption("Powered by Google Gemini")

# Custom instructions
st.sidebar.header("Settings")

instruction = st.sidebar.text_area(
    "Custom Instructions",
    value="You are a helpful AI assistant. Give clear and simple answers."
)

# Clear chat
if st.sidebar.button("Clear Chat"):
    st.session_state.messages = []
    st.rerun()

# Chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# API connection
try:
    api_key = st.secrets["GEMINI_API_KEY"]
    client = genai.Client(api_key=api_key)

except Exception:
    st.error("API key not configured. Please add GEMINI_API_KEY.")
    st.stop()

# Display previous messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# User input
if prompt := st.chat_input("Ask me anything..."):

    st.session_state.messages.append(
        {"role": "user", "content": prompt}
    )

    with st.chat_message("user"):
        st.markdown(prompt)

    # Prepare conversation history
    history = [
        types.Content(
            role="user" if m["role"] == "user" else "model",
            parts=[types.Part.from_text(text=m["content"])]
        )
        for m in st.session_state.messages
    ]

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
                st.markdown(answer)

        st.session_state.messages.append(
            {"role": "assistant", "content": answer}
        )

    except Exception as e:
        st.error(f"Something went wrong: {e}")