"""Step 5 (final app): the multi-agent Wellness Coach with memory, login and guardrails.

Run:  chainlit run app/5_multi_agent.py -w
"""

import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).parent.parent)]

import chainlit as cl  # noqa: E402
from _auth import check_credentials  # noqa: E402
from _streaming import stream_agent_reply, warm_up_knowledge  # noqa: E402
from agents import SQLiteSession  # noqa: E402

from coach.coaches import wellness_coach  # noqa: E402
from coach.config import MEMORY_DB  # noqa: E402
from coach.web_search import connect_mcp  # noqa: E402


@cl.password_auth_callback
def auth_callback(username: str, password: str):
    return check_credentials(username, password)


@cl.set_starters
async def set_starters():
    return [
        cl.Starter(
            label="Build my plan",
            message="I'm 28, male, 78 kg, 176 cm, lightly active. I want to lose fat. "
            "Give me a weekly plan with meals and workouts.",
        ),
        cl.Starter(
            label="Calories in a meal",
            message="How many calories are in a plate of chicken biryani?",
        ),
        cl.Starter(
            label="Calories burned",
            message="How many calories do I burn cycling fast for 45 minutes? I weigh 65 kg.",
        ),
    ]


@cl.on_chat_start
async def on_chat_start():
    warm_up_knowledge()
    await connect_mcp()
    session = SQLiteSession(cl.context.session.id, str(MEMORY_DB))
    cl.user_session.set("agent_session", session)


@cl.on_message
async def on_message(message: cl.Message):
    session = cl.user_session.get("agent_session")
    await stream_agent_reply(wellness_coach, message.content, session)
