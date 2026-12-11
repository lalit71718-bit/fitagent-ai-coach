"""All FitAgent agents.

- nutrition_agent  : single agent with RAG + calculators (used by chatbot steps 2-4)
- workout_agent    : plans workouts and estimates calories burned
- wellness_coach   : multi-agent orchestrator (agents-as-tools + handoff)
"""

from agents import Agent, RunContextWrapper, handoff
from pydantic import BaseModel

from coach.config import MODEL
from coach.guardrails import fitness_topic_guardrail
from coach.web_search import mcp_servers
from coach.tools import (
    body_metrics_tool,
    calorie_lookup_tool,
    calories_burned_tool,
    exercise_lookup_tool,
    portion_calories_tool,
)

SAFETY_NOTE = """
* You are not a doctor. For medical conditions, pregnancy, injuries or eating
  disorders, recommend consulting a qualified professional.
"""

# ---------------------------------------------------------------------------
# 1) Nutrition agent: RAG over the calorie database + optional web search
# ---------------------------------------------------------------------------
NUTRITION_INSTRUCTIONS = f"""
* You are FitAgent, a friendly nutrition assistant. You give concise answers in Markdown.
* For calorie questions ALWAYS use `calorie_lookup_tool`, even if you know the answer,
  because the database is the source of truth. Only use a result if it really matches the food.
* For a portion size, use `portion_calories_tool` instead of doing math yourself.
* For a whole meal: break it into ingredients with realistic gram amounts for ONE serving
  (use web search if it is available and you are unsure of the recipe), look each
  ingredient up, then show a table of ingredients, grams and kcal plus the total.
* When the user gives their weight/height/age/sex, use `body_metrics_tool`.
* Don't call `calorie_lookup_tool` more than 10 times per answer.
{SAFETY_NOTE}
"""

nutrition_agent = Agent(
    name="Nutrition Assistant",
    model=MODEL,
    instructions=NUTRITION_INSTRUCTIONS,
    tools=[calorie_lookup_tool, portion_calories_tool, body_metrics_tool],
    mcp_servers=mcp_servers(),
)

# Same agent, protected by the topic guardrail (used by the chatbot)
nutrition_agent_guarded = nutrition_agent.clone(
    name="Nutrition Assistant (guarded)",
    input_guardrails=[fitness_topic_guardrail],
)

# ---------------------------------------------------------------------------
# 2) Workout agent
# ---------------------------------------------------------------------------
workout_agent = Agent(
    name="Workout Planner",
    model=MODEL,
    instructions=f"""
    * You are a workout planner. You design safe, realistic workouts for the user's
      goal, fitness level, available time and equipment.
    * For every activity, get its MET with `exercise_lookup_tool` and calculate the
      calories with `calories_burned_tool` (assume 70 kg if no weight is given and say so).
    * Output: a list of sessions with activity, duration, intensity and kcal burned.
    {SAFETY_NOTE}
    """,
    tools=[exercise_lookup_tool, calories_burned_tool],
)

# ---------------------------------------------------------------------------
# 3) Plan writer: receives the handoff and formats the final weekly plan
# ---------------------------------------------------------------------------
plan_writer_agent = Agent(
    name="Plan Writer",
    model=MODEL,
    instructions="""
    * You turn the coach's findings into a clean, motivating plan in Markdown.
    * Sections: **Your numbers**, **Daily nutrition**, **Weekly workouts**, **Tips**.
    * Keep every number exactly as provided - never invent new figures.
    * Be concise: max ~350 words.
    """,
    handoff_description="Formats the final personalised nutrition + workout plan.",
)

# ---------------------------------------------------------------------------
# 4) Wellness coach: the orchestrator
# ---------------------------------------------------------------------------


class PlanBrief(BaseModel):
    """What the coach hands over to the Plan Writer."""

    summary: str
    """All numbers, meal ideas and workouts gathered so far."""


async def _on_plan_handoff(ctx: RunContextWrapper[None], brief: PlanBrief) -> None:
    pass  # nothing to do; the brief is visible to the Plan Writer in the history


# A handoff with a real input field. A parameter-less handoff produces a tool
# schema with an empty "properties" object, which Groq rejects with
# "'required' present but 'properties' is missing".
plan_writer_handoff = handoff(
    plan_writer_agent,
    input_type=PlanBrief,
    on_handoff=_on_plan_handoff,
    tool_description_override=(
        "Hand over to the Plan Writer to format the final plan. "
        "Put everything gathered so far in `summary`."
    ),
)

nutrition_tool = nutrition_agent.as_tool(
    tool_name="nutrition_expert",
    tool_description="Answers calorie questions, meal calories and daily calorie targets.",
)
workout_tool = workout_agent.as_tool(
    tool_name="workout_expert",
    tool_description="Designs workouts and calculates calories burned per activity.",
)

wellness_coach = Agent(
    name="Wellness Coach",
    model=MODEL,
    instructions=f"""
    * You are FitAgent's head coach. You coordinate specialist agents.
    * Simple questions: answer using the one specialist you need, then reply directly.
    * When the user asks for a full / personalised plan, follow this workflow:
        1) Use `body_metrics_tool` if the user gave weight, height, age and sex.
        2) Ask `nutrition_expert` for meal ideas that fit the calorie target.
        3) Ask `workout_expert` for a weekly workout schedule with kcal burned.
        4) Hand off everything to the Plan Writer to produce the final plan.
    {SAFETY_NOTE}
    """,
    tools=[body_metrics_tool, nutrition_tool, workout_tool],
    handoffs=[plan_writer_handoff],
    input_guardrails=[fitness_topic_guardrail],
)
