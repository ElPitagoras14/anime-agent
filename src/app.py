import json

import aiosqlite
import chainlit as cl
from pathlib import Path
from langchain_ollama import ChatOllama
from langchain.agents import create_agent
from langchain_core.messages import HumanMessage, ToolMessage
from langchain_openai import ChatOpenAI
from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver

from config import general_settings
from tools import ALL_TOOLS
from prompts import SYSTEM_PROMPT
from dotenv import load_dotenv

load_dotenv()

cl.config.lang = "es"

DB_PATH = Path(__file__).parent.parent / "data" / "checkpoint.db"

MODEL_PROVIDER = general_settings.MODEL_PROVIDER
MODEL_TEMPERATURE = general_settings.MODEL_TEMPERATURE

SUPPORTED_PROVIDERS = [
    "openai",
    "ollama",
]


def get_model():
    if MODEL_PROVIDER not in SUPPORTED_PROVIDERS:
        raise ValueError(f"Unsupported model provider: {MODEL_PROVIDER}")

    if MODEL_PROVIDER == "openai":
        return ChatOpenAI(
            model=general_settings.OPENAI_MODEL,
            temperature=MODEL_TEMPERATURE,
            api_key=general_settings.OPENAI_API_KEY,
        )
    elif MODEL_PROVIDER == "ollama":
        return ChatOllama(
            model=general_settings.OLLANA_MODEL,
            temperature=MODEL_TEMPERATURE,
            base_url=general_settings.OLLAMA_BASE_URL,
        )


async def get_app_agent():
    model = get_model()
    conn = await aiosqlite.connect(DB_PATH)
    memory = AsyncSqliteSaver(conn)
    return create_agent(
        model=model,
        tools=ALL_TOOLS,
        checkpointer=memory,
        system_prompt=SYSTEM_PROMPT,
    )


@cl.set_starters
async def set_starters():
    return [
        cl.Starter(
            label="Buscar anime con 'stone'",
            message="Dame los resultados para la búsqueda de animes que contienen 'stone' en su nombre o título.",
            icon="/public/lightbulb.svg",
        ),
        cl.Starter(
            label="Episodios de 'Boku no Hero Academia'",
            message="Cuántos episodios tiene la última temporada de 'Boku no Hero Academia'?",
            icon="/public/notebook-pen.svg",
        ),
    ]


@cl.on_chat_start
async def on_chat_start():
    agent = await get_app_agent()
    cl.user_session.set("agent", agent)


@cl.on_message
async def on_message(message: cl.Message):
    agent = cl.user_session.get("agent")
    thread_id = cl.context.session.id

    msg = cl.Message(content="")
    used_tools = []

    config = {"configurable": {"thread_id": thread_id}}

    async for chunk in agent.astream(
        {"messages": [HumanMessage(content=message.content)]},
        config=config,
        stream_mode="messages",
    ):
        msg_chunk = chunk[0]
        if isinstance(msg_chunk, ToolMessage):
            tool_name = getattr(msg_chunk, "name", None)
            data = msg_chunk.content

            if tool_name:
                if tool_name == "get_anime_info":
                    parsed_data = json.loads(data)
                    if parsed_data["poster"]:
                        image = cl.Image(
                            url=parsed_data["poster"],
                            name=parsed_data["id"],
                            display="inline",
                        )

                        await cl.Message(
                            content=parsed_data["title"], elements=[image]
                        ).send()

                if tool_name not in used_tools:
                    used_tools.append(tool_name)
            continue
        await msg.stream_token(msg_chunk.content)

    await msg.send()

    if used_tools:
        tool_names = [
            t.replace("_sync", "").replace("_", " ").title() for t in used_tools
        ]
        tools_display = ", ".join(tool_names)
        await cl.Message(content=f"🔍 Tools: **{tools_display}**").send()
