"""Shared helpers for the Chainlit apps.

- stream_agent_reply: stream an agent run into a Chainlit message and show
  each tool call as a collapsible "step".
- warm_up_knowledge: load the vector DB + embedding model in the background
  when a chat opens, so the first question is not slow.
"""

import asyncio
import logging

import chainlit as cl
from agents import InputGuardrailTripwireTriggered, Runner
from openai import APITimeoutError, RateLimitError
from openai.types.responses import ResponseTextDeltaEvent

from coach import knowledge
from coach.guardrails import OFF_TOPIC_REPLY

log = logging.getLogger("fitagent")
_warm_up_task: asyncio.Task | None = None


def warm_up_knowledge() -> None:
    """Start loading the knowledge base once per server process."""
    global _warm_up_task
    if _warm_up_task is None:
        _warm_up_task = asyncio.create_task(asyncio.to_thread(knowledge.warm_up))


async def stream_agent_reply(agent, user_input: str, session=None) -> None:
    if _warm_up_task is not None and not _warm_up_task.done():
        async with cl.Step(name="Loading food & exercise database", type="tool"):
            try:
                await asyncio.shield(_warm_up_task)
            except Exception:
                log.exception("Knowledge warm-up failed")

    msg = cl.Message(content="")
    try:
        result = Runner.run_streamed(agent, user_input, session=session)
        async for event in result.stream_events():
            if event.type == "raw_response_event" and isinstance(
                event.data, ResponseTextDeltaEvent
            ):
                await msg.stream_token(event.data.delta)

            elif event.type == "run_item_stream_event" and event.name == "tool_called":
                raw = event.item.raw_item
                name = getattr(raw, "name", None) or getattr(raw, "type", "tool")
                async with cl.Step(name=name, type="tool") as step:
                    step.input = getattr(raw, "arguments", "")

            elif (
                event.type == "agent_updated_stream_event"
                and event.new_agent.name != agent.name  # only real handoffs
            ):
                await msg.stream_token(f"\n\n*→ {event.new_agent.name}*\n\n")

    except InputGuardrailTripwireTriggered:
        # The guardrail runs in parallel, so some text may already be on screen.
        msg.content = OFF_TOPIC_REPLY
    except RateLimitError:
        msg.content += (
            "\n\n⚠️ The AI provider's rate limit was reached (free tiers allow only a "
            "few requests per minute). Please wait a minute and try again."
        )
    except APITimeoutError:
        msg.content += "\n\n⚠️ The AI provider took too long to answer. Please try again."
    except Exception as e:  # never leave the user with an endless spinner
        detail = getattr(e, "body", None) or e  # Gemini puts the reason in .body
        log.exception("Agent run failed: %s", detail)
        msg.content += f"\n\n⚠️ Sorry, something went wrong: `{type(e).__name__}: {detail}`"

    if msg.streaming:
        await msg.update()  # message already exists in the UI
    else:
        await msg.send()
