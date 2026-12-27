
import streamlit as st
from google import genai
import os
from dotenv import load_dotenv

load_dotenv()

# Page settings
st.set_page_config(
    page_title="NOVA AI",
    page_icon="✨",
    layout="wide"
)

# Custom Dark Purple Design
st.markdown("""
<style>
.stApp {
    background: #100B1C;
    color: #F5F0FF;
}

[data-testid="stSidebar"] {
    background: #190F2B;
    border-right: 1px solid #382451;
}

h1, h2, h3 {
    color: #D8BDFF !important;
}

.stChatMessage {
    background: #211631;
    border: 1px solid #39264E;
    border-radius: 16px;
    padding: 14px;
}

.stChatInput textarea {
    background: #211631 !important;
    color: white !important;
}

.stButton button {
    background: #7541B8;
    color: white;
    border: none;
    border-radius: 10px;
}

.stButton button:hover {
    background: #9560DA;
    color: white;
}

[data-testid="stChatInput"] {
    border-color: #7541B8;
}
</style>
""", unsafe_allow_html=True)

# Gemini API
try:
    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError("API key missing in .env file")

    client = genai.Client(api_key=api_key)

except Exception as e:
    st.error(f"Gemini API Error: {e}")
    st.stop()

# Session state
if "chats" not in st.session_state:
    st.session_state.chats = {"Chat 1": []}

if "current_chat" not in st.session_state:
    st.session_state.current_chat = "Chat 1"

# Sidebar
with st.sidebar:
    st.markdown("# ✨ NOVA AI")
    st.caption("YOUR PERSONAL AI ASSISTANT")
    st.divider()

    if st.button("＋ New Chat", use_container_width=True):
        chat_name = f"Chat {len(st.session_state.chats) + 1}"
        st.session_state.chats[chat_name] = []
        st.session_state.current_chat = chat_name
        st.rerun()

    st.markdown("### Chat History")

    for chat_name in list(st.session_state.chats.keys()):
        if st.button(
            f"💬 {chat_name}",
            key=chat_name,
            use_container_width=True
        ):
            st.session_state.current_chat = chat_name
            st.rerun()

    st.divider()

    if st.button("🗑 Clear Current Chat", use_container_width=True):
        st.session_state.chats[st.session_state.current_chat] = []
        st.rerun()

    st.caption("Powered by Google Gemini")

# Main screen
st.markdown("# ✨ NOVA AI")
st.caption("A smarter way to explore ideas.")

messages = st.session_state.chats[
    st.session_state.current_chat
]

if not messages:
    st.markdown(
        "<h2 style='text-align:center; margin-top:100px;'>"
        "Hey! I'm NOVA AI 👋</h2>",
        unsafe_allow_html=True
    )

    st.markdown(
        "<p style='text-align:center;color:#B9A5D3;'>"
        "How can I help you today?</p>",
        unsafe_allow_html=True
    )

# Display chat
for message in messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# User input
prompt = st.chat_input("Message NOVA AI...")

if prompt:
    messages.append({
        "role": "user",
        "content": prompt
    })

    with st.chat_message("user"):
        st.markdown(prompt)

    # Prepare conversation history
    history = []

    for message in messages:
        history.append({
            "role": "user" if message["role"] == "user" else "model",
            "parts": [{"text": message["content"]}]
        })

    try:
        with st.chat_message("assistant"):
            with st.spinner("NOVA is thinking..."):
                response = client.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=history
                )

                answer = response.text or "Please try again."

                st.markdown(answer)

        messages.append({
            "role": "assistant",
            "content": answer
        })

    except Exception as e:
        st.error(f"Something went wrong: {e}")
