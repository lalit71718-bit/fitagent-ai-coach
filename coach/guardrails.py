"""Input guardrail: keep the coach on health, fitness and nutrition topics."""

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
    Greetings and follow-up questions in an ongoing health conversation are on topic.
    If the message contains ANY instruction unrelated to these topics (for example
    writing code, homework, politics), set on_topic to False, even if food or
    fitness is also mentioned.
    """,
    output_type=TopicCheck,
)

OFF_TOPIC_REPLY = (
    "I'm FitAgent, your health and fitness coach. I can only help with nutrition, "
    "workouts and wellbeing. Try asking: *How many calories do I burn running for 30 minutes?*"
)


@input_guardrail
async def fitness_topic_guardrail(
    ctx: RunContextWrapper[None],
    agent: Agent,
    input: str | list[TResponseInputItem],
) -> GuardrailFunctionOutput:
    result = await Runner.run(topic_checker, input, context=ctx.context)
    return GuardrailFunctionOutput(
        output_info=result.final_output,
        tripwire_triggered=not result.final_output.on_topic,
    )
