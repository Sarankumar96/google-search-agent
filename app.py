import uuid
import streamlit as st
from dotenv import load_dotenv

from langchain_community.utilities import GoogleSerperAPIWrapper
from langchain_groq import ChatGroq
from langchain.agents import create_agent
from langgraph.checkpoint.memory import MemorySaver

load_dotenv()

# Page config — must be the first Streamlit call
st.set_page_config(
    page_title="Search Agent",
    page_icon="🔎",
    layout="centered",
    initial_sidebar_state="expanded",
)

# chat-app UI
st.markdown(
    """
    <style>
        /* Overall app background */
        .stApp {
            background: linear-gradient(180deg, #0f172a 0%, #111827 100%);
        }

        /* Header */
        .app-header {
            display: flex;
            align-items: center;
            gap: 0.6rem;
            padding: 0.5rem 0 1.2rem 0;
        }
        .app-header h1 {
            font-size: 1.6rem;
            margin: 0;
            color: #f8fafc;
        }
        .app-header p {
            margin: 0;
            color: #94a3b8;
            font-size: 0.9rem;
        }

        /* Chat bubbles */
        [data-testid="stChatMessage"] {
            border-radius: 14px;
            padding: 0.4rem 0.2rem;
        }

        /* Sidebar */
        section[data-testid="stSidebar"] {
            background-color: #0b1220;
            border-right: 1px solid #1e293b;
        }
        section[data-testid="stSidebar"] h2, 
        section[data-testid="stSidebar"] h3 {
            color: #f1f5f9;
        }

        /* Badge for status pills */
        .status-pill {
            display: inline-block;
            padding: 2px 10px;
            border-radius: 999px;
            font-size: 0.75rem;
            font-weight: 600;
            margin-bottom: 4px;
        }
        .status-ok { background-color: #14532d; color: #86efac; }
        .status-bad { background-color: #7f1d1d; color: #fca5a5; }

        /* Chat input box */
        [data-testid="stChatInput"] {
            border-radius: 12px;
        }

        /* Example query chips */
        div[data-testid="column"] button {
            border-radius: 20px !important;
            border: 1px solid #334155 !important;
            background-color: #1e293b !important;
            color: #e2e8f0 !important;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

# Agent setup (cached so it's built once per session, not on every rerun)
@st.cache_resource(show_spinner=False)
def build_agent(model_name: str, temperature: float):
    model = ChatGroq(model=model_name, temperature=temperature)
    search = GoogleSerperAPIWrapper()
    memory = MemorySaver()
    agent = create_agent(
        model=model,
        tools=[search.run],
        system_prompt="You are an agent and can search for any question on google.",
        checkpointer=memory,
    )
    return agent


def env_status(var_name: str) -> bool:
    import os
    return bool(os.getenv(var_name))


# Session state
if "messages" not in st.session_state:
    st.session_state.messages = [] 

if "thread_id" not in st.session_state:
    st.session_state.thread_id = str(uuid.uuid4())

# Sidebar — settings, status, controls
with st.sidebar:
    st.markdown("## ⚙️ Settings")

    model_name = st.selectbox(
        "Model",
        options=["openai/gpt-oss-20b", "openai/gpt-oss-120b", "llama-3.3-70b-versatile"],
        index=0,
        help="Groq-hosted model used by the agent.",
    )
    temperature = st.slider("Temperature", 0.0, 1.0, 0.3, 0.05)

    st.markdown("---")

    if st.button("🆕 New chat", use_container_width=True):
        # A "thread" IS the conversation, so starting a new one must
        # also clear what's on screen — otherwise old messages stay
        # visible and it looks like nothing happened. No need to
        # rebuild the cached agent itself, only the thread_id changes.
        st.session_state.messages = []
        st.session_state.thread_id = str(uuid.uuid4())
        st.rerun()
    st.markdown("---")
    st.caption("Built with LangGraph + Groq + Serper 🔎")

# Header
st.markdown(
    """
    <div class="app-header">
        <h1>🔎 Google Search Agent</h1>
    </div>
    <p style="color:#94a3b8; margin-top:-0.8rem;">
        Ask anything — I'll search Google when I need to and give you a grounded answer.
    </p>
    """,
    unsafe_allow_html=True,
)

if not (env_status("GROQ_API_KEY") and env_status("SERPER_API_KEY")):
    st.warning(
        "Missing API key(s). Add `GROQ_API_KEY` and `SERPER_API_KEY` to your `.env` file "
        "before chatting.",
        icon="⚠️",
    )

# Example query chips (only shown before the first message)
if not st.session_state.messages:
    st.markdown("**Try asking:**")
    examples = [
        "What's the latest iPhone model?",
        "Who won the last F1 race?",
        "Current weather in Chandigarh ?",
    ]
    cols = st.columns(len(examples))
    example_clicked = None
    for c, ex in zip(cols, examples):
        with c:
            if st.button(ex, use_container_width=True):
                example_clicked = ex
else:
    example_clicked = None

# Render chat history
for msg in st.session_state.messages:
    avatar = "🧑" if msg["role"] == "user" else "🔎"
    with st.chat_message(msg["role"], avatar=avatar):
        st.markdown(msg["content"])

# Chat input
user_query = st.chat_input("Ask me anything...")
if example_clicked:
    user_query = example_clicked

if user_query:
    # Show user message immediately
    st.session_state.messages.append({"role": "user", "content": user_query})
    with st.chat_message("user", avatar="🧑"):
        st.markdown(user_query)

    # Build/fetch cached agent
    try:
        agent = build_agent(model_name, temperature)
    except Exception as e:
        st.error(f"Failed to initialize agent: {e}")
        st.stop()

    # Get response
    with st.chat_message("assistant", avatar="🔎"):
        with st.spinner("Searching and thinking..."):
            try:
                response = agent.invoke(
                    {"messages": [{"role": "user", "content": user_query}]},
                    {"configurable": {"thread_id": st.session_state.thread_id}},
                )
                answer = response["messages"][-1].content
            except Exception as e:
                answer = f"⚠️ Something went wrong: {e}"
        st.markdown(answer)

    st.session_state.messages.append({"role": "assistant", "content": answer})
