import streamlit as st
from router import route_query
from memory import add_message
from rag_engine import ingest_pdf
import datetime
import os

# -----------------------
# Ensure folders exist
# -----------------------

os.makedirs("data/docs", exist_ok=True)

# -----------------------
# Page config
# -----------------------

st.set_page_config(
    page_title="Smart AI Assistant",
    page_icon="🤖",
    layout="wide"
)

# -----------------------
# Custom CSS
# -----------------------

st.markdown("""
<style>

body {
    background-color: #0e1117;
}

/* Center chat area */

.chat-wrapper{
    max-width:900px;
    margin:auto;
}

/* User message RIGHT */

.user-container{
    display:flex;
    justify-content:flex-end;
}

.user-bubble{
    background:#2563eb;
    color:white;
    padding:12px 16px;
    border-radius:16px;
    max-width:70%;
    margin:6px;
}

/* Bot message LEFT */

.bot-container{
    display:flex;
    justify-content:flex-start;
}

.bot-bubble{
    background:#1f2937;
    color:#e5e7eb;
    padding:12px 16px;
    border-radius:16px;
    max-width:70%;
    margin:6px;
}

.timestamp{
    font-size:11px;
    opacity:0.6;
}

/* Center Title */

.title{
    text-align:center;
    font-size:34px;
    font-weight:bold;
    margin-bottom:30px;
}

</style>
""", unsafe_allow_html=True)

# -----------------------
# Sidebar
# -----------------------

with st.sidebar:

    st.title("🤖 Smart AI")

    st.write("Advanced AI assistant")

    if st.button("🧹 Clear Chat"):
        st.session_state.messages = []
        st.rerun()

    st.divider()

    st.title("📚 Knowledge Base")

    uploaded_file = st.file_uploader("Upload PDF", type="pdf")

    if uploaded_file:

        save_path = f"data/docs/{uploaded_file.name}"

        with open(save_path, "wb") as f:
            f.write(uploaded_file.getbuffer())

        if "processed_files" not in st.session_state:
            st.session_state.processed_files = []

        if uploaded_file.name not in st.session_state.processed_files:

            ingest_pdf(save_path)

            st.session_state.processed_files.append(uploaded_file.name)

            st.success("PDF added to knowledge base!")

        else:
            st.info("PDF already added.")

# -----------------------
# Title
# -----------------------

st.markdown('<div class="title">💬 Smart AI Assistant</div>', unsafe_allow_html=True)

# -----------------------
# Session memory
# -----------------------

if "messages" not in st.session_state:
    st.session_state.messages = []

# -----------------------
# Chat history
# -----------------------

for msg in st.session_state.messages:

    timestamp = msg.get("time","")

    if msg["role"] == "user":

        st.markdown(f"""
        <div class="user-container">
            <div class="user-bubble">
                {msg["content"]}
                <div class="timestamp">{timestamp}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    else:

        st.markdown(f"""
        <div class="bot-container">
            <div class="bot-bubble">
                {msg["content"]}
                <div class="timestamp">{timestamp}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

# -----------------------
# Chat input
# -----------------------

user_input = st.chat_input("Ask me anything...")

if user_input:

    now = datetime.datetime.now().strftime("%H:%M")

    # Save user message
    add_message(st.session_state.messages, "user", user_input)
    st.session_state.messages[-1]["time"] = now

    # Show user message immediately
    st.markdown(f"""
    <div class="user-container">
        <div class="user-bubble">
            {user_input}
            <div class="timestamp">{now}</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Streaming container
    response_container = st.empty()

    reply = ""

    for chunk in route_query(
        st.session_state.messages,
        user_input
    ):

        reply += chunk

        response_container.markdown(f"""
        <div class="bot-container">
            <div class="bot-bubble">
                {reply}
            </div>
        </div>
        """, unsafe_allow_html=True)

    # Save assistant response
    add_message(
        st.session_state.messages,
        "assistant",
        reply
    )

    st.session_state.messages[-1]["time"] = now

    st.rerun()