"""Step 3: add short-term memory.

Each browser chat gets its own SQLite session (keyed by Chainlit's session id),
so different users never see each other's history.
Run:  chainlit run app/3_memory.py -w
"""

import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).parent.parent)]

import chainlit as cl  # noqa: E402
from _streaming import stream_agent_reply, warm_up_knowledge  # noqa: E402
from agents import SQLiteSession  # noqa: E402

from coach.coaches import nutrition_agent_guarded  # noqa: E402
from coach.config import MEMORY_DB  # noqa: E402
from coach.web_search import connect_mcp  # noqa: E402


@cl.on_chat_start
async def on_chat_start():
    warm_up_knowledge()
    await connect_mcp()
    session = SQLiteSession(cl.context.session.id, str(MEMORY_DB))
    cl.user_session.set("agent_session", session)
    await cl.Message(
        content="Hi, I'm **FitAgent** 💪 Ask me about calories, meals or your daily calorie needs."
    ).send()


@cl.on_message
async def on_message(message: cl.Message):
    session = cl.user_session.get("agent_session")
    await stream_agent_reply(nutrition_agent_guarded, message.content, session)
