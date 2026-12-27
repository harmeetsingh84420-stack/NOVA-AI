
import streamlit as st
from google import genai
import uuid

st.set_page_config(
    page_title="NOVA AI",
    page_icon="🚀",
    layout="wide"
)

# API Connection
client = genai.Client(
    api_key=st.secrets["GEMINI_API_KEY"]
)

# Custom CSS
st.markdown("""
<style>
.stApp {
    background: radial-gradient(circle at top right, #301052, #10051f 65%);
    color: white;
}

header, footer {
    visibility: hidden;
}

[data-testid="stSidebar"] {
    background: #13091f;
    border-right: 1px solid #39204f;
}

[data-testid="stSidebar"] h1 {
    color: #c084fc;
}

h1 {
    color: #e9d5ff;
}

.welcome {
    text-align: center;
    padding-top: 100px;
}

.welcome h1 {
    font-size: 48px;
    background: linear-gradient(90deg,#c084fc,#f0abfc);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

.welcome p {
    color: #b9a5cc;
    font-size: 17px;
}

.stChatMessage {
    background: rgba(110, 50, 160, 0.16);
    border: 1px solid rgba(192,132,252,0.2);
    border-radius: 18px;
    padding: 18px;
    margin-bottom: 12px;
}

.stChatInput textarea {
    color: black !important;
    -webkit-text-fill-color: black !important;
    caret-color: black !important;
}

.stChatInput textarea::placeholder {
    color: #777777 !important;
}

/* NOVA AI output text - White */
[data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] {
    color: white !important;
}

[data-testid="stChatMessage"] p {
    color: white !important;
}

.stChatInput {
    border: 1px solid #8b5cf6 !important;
    border-radius: 18px !important;
}

.stButton button {
    background: #29133e;
    color: white;
    border: 1px solid #7445a1;
    border-radius: 12px;
    width: 100%;
}

.stButton button:hover {
    background: #663399;
    border-color: #c084fc;
}
</style>
""", unsafe_allow_html=True)


# Chat storage
if "chats" not in st.session_state:
    st.session_state.chats = {}

if "current_chat" not in st.session_state:
    chat_id = str(uuid.uuid4())
    st.session_state.chats[chat_id] = {
        "title": "New Chat",
        "messages": []
    }
    st.session_state.current_chat = chat_id


# Sidebar
with st.sidebar:

    st.title("🚀 NOVA AI")
    st.caption("Your Personal AI Assistant")

    if st.button("＋ New Chat"):
        chat_id = str(uuid.uuid4())
        st.session_state.chats[chat_id] = {
            "title": "New Chat",
            "messages": []
        }
        st.session_state.current_chat = chat_id
        st.rerun()

    st.divider()
    st.subheader("Your Conversations")

    for cid, data in reversed(list(st.session_state.chats.items())):
        if st.button("💬 " + data["title"], key=cid):
            st.session_state.current_chat = cid
            st.rerun()


# Main screen
chat = st.session_state.chats[
    st.session_state.current_chat
]

if not chat["messages"]:

    st.markdown("""
    <div class="welcome">
        <h1>Welcome to NOVA AI</h1>
        <p>Your intelligent assistant. Ask anything, explore everything.</p>
    </div>
    """, unsafe_allow_html=True)

    st.write("")
    st.write("")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.info("💡 **Ideas**\n\nGet creative ideas and suggestions.")

    with col2:
        st.info("📚 **Learning**\n\nUnderstand new topics easily.")

    with col3:
        st.info("💻 **Coding**\n\nGet help with Python and coding.")


# Display messages
for msg in chat["messages"]:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])


# User input
prompt = st.chat_input("Message NOVA AI...")

if prompt:

    chat["messages"].append({
        "role": "user",
        "content": prompt
    })

    if chat["title"] == "New Chat":
        chat["title"] = prompt[:25]

    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):

        with st.spinner("NOVA is thinking..."):

            history = [
                {
                    "role": "user" if m["role"] == "user" else "model",
                    "parts": [{"text": m["content"]}]
                }
                for m in chat["messages"]
            ]

            try:
                response = client.models.generate_content(
                    model="gemini-3.5-flash-lite",
                    contents=history
                )

                answer = response.text or "No response received."

            except Exception as e:
                answer = f"Error: {e}"

            st.markdown(answer)

    chat["messages"].append({
        "role": "assistant",
        "content": answer
    })

    st.rerun()
