"""Step 4: protect the app with a username/password login.

Needs CHAINLIT_AUTH_SECRET, CHAINLIT_USERNAME and CHAINLIT_PASSWORD in .env
(create the secret with `chainlit create-secret`).
Run:  chainlit run app/4_authentication.py -w
"""

import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).parent.parent)]

import chainlit as cl  # noqa: E402
from _auth import check_credentials  # noqa: E402
from _streaming import stream_agent_reply, warm_up_knowledge  # noqa: E402
from agents import SQLiteSession  # noqa: E402

from coach.coaches import nutrition_agent_guarded  # noqa: E402
from coach.config import MEMORY_DB  # noqa: E402
from coach.web_search import connect_mcp  # noqa: E402


@cl.password_auth_callback
def auth_callback(username: str, password: str):
    return check_credentials(username, password)


@cl.on_chat_start
async def on_chat_start():
    warm_up_knowledge()
    await connect_mcp()
    session = SQLiteSession(cl.context.session.id, str(MEMORY_DB))
    cl.user_session.set("agent_session", session)
    user = cl.user_session.get("user")
    name = user.identifier if user else "there"
    await cl.Message(content=f"Welcome, **{name}**! What are we working on today?").send()


@cl.on_message
async def on_message(message: cl.Message):
    session = cl.user_session.get("agent_session")
    await stream_agent_reply(nutrition_agent_guarded, message.content, session)
