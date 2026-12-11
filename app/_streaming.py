"""Shared helper: stream an agent run into a Chainlit message.

Shows each tool call as a collapsible "step" so users can see what the agent did.
"""

import chainlit as cl
from agents import InputGuardrailTripwireTriggered, Runner
from openai.types.responses import ResponseTextDeltaEvent

from coach.guardrails import OFF_TOPIC_REPLY


async def stream_agent_reply(agent, user_input: str, session=None) -> None:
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

            elif event.type == "agent_updated_stream_event":
                await msg.stream_token(f"\n\n*→ {event.new_agent.name}*\n\n")

    except InputGuardrailTripwireTriggered:
        # The guardrail runs in parallel, so some text may already be on screen.
        msg.content = OFF_TOPIC_REPLY

    if msg.streaming:
        await msg.update()  # message already exists in the UI
    else:
        await msg.send()
