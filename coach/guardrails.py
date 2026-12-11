"""Input guardrail: keep the coach on health, fitness and nutrition topics.

The checker answers with one plain-text line instead of a structured (JSON
schema) output, because not every OpenAI-compatible provider supports
structured outputs reliably (e.g. some Groq models).
"""

from agents import (
    Agent,
    GuardrailFunctionOutput,
    RunContextWrapper,
    Runner,
    TResponseInputItem,
    input_guardrail,
)
from pydantic import BaseModel

from coach.config import MODEL
from coach.messages import latest_user_message


class TopicCheck(BaseModel):
    on_topic: bool
    """True if the request is only about food, nutrition, exercise, fitness or general wellbeing."""
    reason: str


topic_checker = Agent(
    name="Topic guardrail",
    model=MODEL,
    instructions="""
    Decide whether the user's latest message is about food, nutrition, exercise,
    fitness, sleep or general wellbeing.
    These are also ON_TOPIC:
    - greetings, thanks and small talk ("hi", "thank you", "ok")
    - questions about the assistant itself ("what can you do?", "which questions
      can you answer?", "give me example questions", "who are you?")
    - follow-up questions in an ongoing health conversation ("and with milk?")
    If the message contains ANY instruction unrelated to these topics (for example
    writing code, homework, politics), it is off topic, even if food or fitness
    is also mentioned.

    Reply with exactly one line and nothing else:
    ON_TOPIC: <short reason>
    or
    OFF_TOPIC: <short reason>
    """,
)

OFF_TOPIC_REPLY = (
    "I'm FitAgent, your health and fitness coach. I can only help with nutrition, "
    "workouts and wellbeing. Try asking: *How many calories do I burn running for 30 minutes?*"
)


def parse_verdict(text: str) -> TopicCheck:
    """Turn the checker's one-line answer into a TopicCheck.

    Anything that is not clearly OFF_TOPIC counts as on topic (fail open), so a
    chatty model never blocks a legitimate health question.
    """
    line = (text or "").strip()
    verdict, _, reason = line.partition(":")
    off = verdict.strip().upper().replace(" ", "_") == "OFF_TOPIC"
    return TopicCheck(on_topic=not off, reason=reason.strip() or line)


@input_guardrail
async def fitness_topic_guardrail(
    ctx: RunContextWrapper[None],
    agent: Agent,
    input: str | list[TResponseInputItem],
) -> GuardrailFunctionOutput:
    # Only check the latest user message. Sending the whole history (with earlier
    # tool calls) to this tool-less agent makes some models try to call tools.
    latest = latest_user_message(input) or str(input)
    result = await Runner.run(topic_checker, latest, context=ctx.context)
    check = parse_verdict(str(result.final_output))
    return GuardrailFunctionOutput(
        output_info=check,
        tripwire_triggered=not check.on_topic,
    )
