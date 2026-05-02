import sqlite3
import streamlit as st
from pathlib import Path
from config import general_settings
from database import (
    init_db,
    create_session,
    get_all_sessions,
    delete_session,
    update_session_title,
    update_session_timestamp,
    get_session,
)
from langchain.agents import create_agent
from langchain_core.messages import HumanMessage, ToolMessage
from langchain_openai import ChatOpenAI
from langchain_ollama import ChatOllama
from langgraph.checkpoint.sqlite import SqliteSaver
from tools import ALL_TOOLS_SYNC as ALL_TOOLS
from prompts import SYSTEM_PROMPT

st.set_page_config(page_title="Anime Agent", page_icon="🎬", layout="wide")

init_db()

DB_PATH = Path(__file__).parent.parent / "checkpoints.db"


def _get_sqlite_saver() -> SqliteSaver:
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    return SqliteSaver(conn)


def _get_model_for_app():
    return ChatOpenAI(
        model=general_settings.APP_MODEL,
        temperature=general_settings.APP_TEMPERATURE,
        api_key=general_settings.OPENAI_API_KEY,
    )


def get_agent():
    model = _get_model_for_app()
    memory = _get_sqlite_saver()
    return create_agent(
        model=model,
        tools=ALL_TOOLS,
        checkpointer=memory,
        system_prompt=SYSTEM_PROMPT,
    )


def get_thread_messages(thread_id: str) -> list:
    try:
        agent = get_agent()
        config = {"configurable": {"thread_id": thread_id}}
        state = agent.get_state(config)
        if state and state.values and "messages" in state.values:
            messages = []
            for msg in state.values["messages"]:
                if hasattr(msg, "type") and hasattr(msg, "content"):
                    msg_type = msg.type
                    if msg_type == "human":
                        messages.append(("user", msg.content, []))
                    elif msg_type == "ai" and msg.content.strip():
                        messages.append(("assistant", msg.content, []))
            return messages
    except Exception:
        pass
    return []


def generate_title(prompt: str) -> str:
    limited_prompt = prompt[:200]
    model = ChatOllama(model="gemma4:e4b", temperature=0.3)
    response = model.invoke(
        f"Genera un título muy corto (máximo 4 palabras) para esta conversación de anime. Solo responde con el título, sin comillas ni explicación: {limited_prompt}"
    )
    return response.content.strip()


def init_session():
    if "current_thread_id" not in st.session_state:
        sessions = get_all_sessions()
        if sessions:
            st.session_state.current_thread_id = sessions[0][1]
        else:
            st.session_state.current_thread_id = create_session()
    if "messages" not in st.session_state:
        st.session_state.messages = get_thread_messages(
            st.session_state.current_thread_id
        )
    if "sessions" not in st.session_state:
        st.session_state.sessions = get_all_sessions()


def load_session(thread_id: str):
    st.session_state.current_thread_id = thread_id
    messages = get_thread_messages(thread_id)
    st.session_state.messages = messages
    st.rerun()


def create_new_session():
    thread_id = create_session()
    st.session_state.current_thread_id = thread_id
    st.session_state.messages = []
    st.session_state.sessions = get_all_sessions()
    st.rerun()


def handle_delete_session(thread_id: str):
    delete_session(thread_id)
    remaining = get_all_sessions()
    if remaining:
        load_session(remaining[0][1])
    else:
        new_thread = create_session()
        st.session_state.current_thread_id = new_thread
        st.session_state.messages = []
    st.session_state.sessions = get_all_sessions()
    st.rerun()


init_session()


with st.sidebar:
    st.header("⚙️ Configuración del Agente")

    with st.expander("Información", expanded=True):
        st.write(f"**Modelo:** {general_settings.APP_MODEL}")
        st.write(f"**Proveedor:** {general_settings.APP_PROVIDER.title()}")
        st.write(f"**Temperatura:** {general_settings.APP_TEMPERATURE}")

    if st.button("➕ Nueva Conversación", use_container_width=True):
        create_new_session()

    st.subheader("💬 Historial")

    sessions_list = get_all_sessions()
    for session in sessions_list:
        is_active = session[1] == st.session_state.current_thread_id
        col1, col2 = st.columns([4, 1])
        with col1:
            if st.button(
                session[2],
                key=f"session_{session[1]}",
                use_container_width=True,
                type="secondary" if not is_active else "primary",
            ):
                load_session(session[1])
        with col2:
            if st.button("🗑️", key=f"delete_{session[1]}"):
                handle_delete_session(session[1])

st.title("🎬 Anime Agent")

for item in st.session_state.messages:
    role = item[0]
    content = item[1]
    tools = item[2] if len(item) > 2 else []
    with st.chat_message(role):
        st.markdown(content)
        if role == "assistant" and tools:
            tool_names = [
                t.replace("_sync", "").replace("_", " ").title() for t in tools
            ]
            tools_display = ", ".join(tool_names)
            st.info(f"🔍 Tools: **{tools_display}**", icon="ℹ️")

prompt = st.chat_input("¿Qué anime quieres buscar?")
if not prompt:
    st.stop()

current_session = get_session(st.session_state.current_thread_id)
is_first_message = current_session and current_session[2] == "Nueva conversación"

if is_first_message:
    title = generate_title(prompt)
    update_session_title(st.session_state.current_thread_id, title)

update_session_timestamp(st.session_state.current_thread_id)
st.session_state.sessions = get_all_sessions()

with st.chat_message("user"):
    st.markdown(prompt)

with st.chat_message("assistant"):
    response_container = st.empty()
    full_response = ""
    used_tools = []

    agent = get_agent()
    config = {"configurable": {"thread_id": st.session_state.current_thread_id}}
    for chunk in agent.stream(
        {"messages": [HumanMessage(content=prompt)]},
        config=config,
        stream_mode="messages",
    ):
        message = chunk[0]
        if isinstance(message, ToolMessage):
            tool_name = getattr(message, "name", None)
            if tool_name and tool_name not in used_tools:
                used_tools.append(tool_name)
            continue
        full_response += message.content
        response_container.markdown(full_response + "▌" if full_response else "")

response_container.markdown(full_response)

st.session_state.messages.append(("user", prompt, []))
st.session_state.messages.append(("assistant", full_response, used_tools))
st.rerun()
