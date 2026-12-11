"""Step 2: connect the chatbot to an agent (RAG + calculators), with streaming.

No memory yet: every message is answered on its own.
Run:  chainlit run app/2_agentic_chatbot.py -w
"""

import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).parent.parent)]

import chainlit as cl  # noqa: E402
from _streaming import stream_agent_reply, warm_up_knowledge  # noqa: E402

from coach.coaches import nutrition_agent  # noqa: E402
from coach.web_search import connect_mcp  # noqa: E402


@cl.on_chat_start
async def on_chat_start():
    warm_up_knowledge()
    await connect_mcp()


@cl.on_message
async def on_message(message: cl.Message):
    await stream_agent_reply(nutrition_agent, message.content)
