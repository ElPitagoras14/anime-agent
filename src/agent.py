import sqlite3
from pathlib import Path

from langchain.agents import create_agent
from langchain_core.messages import HumanMessage, BaseMessage
from langchain_openai import ChatOpenAI
from langchain_ollama import ChatOllama
from langgraph.checkpoint.sqlite import SqliteSaver
from dotenv import find_dotenv, load_dotenv

from config import general_settings
from tools import ALL_TOOLS_SYNC as ALL_TOOLS
from prompts import SYSTEM_PROMPT

load_dotenv(find_dotenv(filename=".env", usecwd=True))

DB_PATH = Path(__file__).parent.parent / "checkpoints.db"


def _get_sqlite_saver() -> SqliteSaver:
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    return SqliteSaver(conn)


def _get_model_for_title() -> ChatOllama:
    return ChatOllama(model="gemma4:e4b", temperature=0.3)


def _get_model_for_app() -> ChatOpenAI:
    return ChatOpenAI(
        model=general_settings.APP_MODEL,
        temperature=general_settings.APP_TEMPERATURE,
        api_key=general_settings.OPENAI_API_KEY,
    )


def get_agent():
    model = _get_model_for_app()
    memory = _get_sqlite_saver()
    agent = create_agent(
        model=model,
        tools=ALL_TOOLS,
        checkpointer=memory,
        system_prompt=SYSTEM_PROMPT,
    )
    return agent


def generate_title(prompt: str) -> str:
    limited_prompt = prompt[:200]
    model = _get_model_for_title()
    response = model.invoke(
        f"Genera un título muy corto (máximo 4 palabras) para esta conversación de anime. Solo responde con el título, sin comillas ni explicación: {limited_prompt}"
    )
    return response.content.strip()


def stream_agent(message: str, thread_id: str):
    agent = get_agent()
    config = {"configurable": {"thread_id": thread_id}}
    for chunk in agent.stream(
        {"messages": [HumanMessage(content=message)]},
        config=config,
    ):
        yield chunk


def get_chat_history(thread_id: str) -> list[tuple[str, str]]:
    agent = get_agent()
    config = {"configurable": {"thread_id": thread_id}}
    state = agent.get_state(config)
    messages = []
    if state and state.values:
        for msg in state.values.get("messages", []):
            if isinstance(msg, HumanMessage):
                messages.append(("user", msg.content))
            elif isinstance(msg, BaseMessage):
                messages.append(("assistant", msg.content))
    return messages
