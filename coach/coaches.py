"""All FitAgent agents.

- nutrition_agent  : single agent with RAG + calculators (used by chatbot steps 2-4)
- workout_agent    : plans workouts and estimates calories burned
- wellness_coach   : multi-agent orchestrator (agents-as-tools + handoff)
"""

import json

from agents import Agent, HandoffInputData, RunContextWrapper, handoff
from pydantic import BaseModel

from coach.messages import latest_user_message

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

# How every user-facing answer must look. The chat UI renders Markdown but NOT
# LaTeX, so math must be written as plain text.
FORMAT_RULES = """
* Answer format (very important):
  - Write GitHub Markdown only. NEVER use LaTeX: no \\text, \\frac, \\times,
    no [ ... ] or $$ ... $$ math blocks.
  - Write formulas as plain text in inline code, e.g. `MET x 3.5 x kg / 200 x minutes`.
  - Start with the answer in one bold line, e.g. **About 512 kcal in 45 minutes.**
  - Then 2-5 short bullet points or one small table with the key numbers.
  - Round numbers sensibly (kcal to whole numbers). Keep it under ~150 words,
    unless the user asked for a full plan.
  - Don't ask for missing details before answering: assume sensible defaults
    (70 kg, moderate pace), say what you assumed, and offer to recalculate.
  - End with at most one short follow-up suggestion in italics.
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
{FORMAT_RULES}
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
    {FORMAT_RULES}
    """,
    tools=[exercise_lookup_tool, calories_burned_tool],
)

# ---------------------------------------------------------------------------
# 3) Plan writer: receives the handoff and formats the final weekly plan
# ---------------------------------------------------------------------------
plan_writer_agent = Agent(
    name="Plan Writer",
    model=MODEL,
    instructions=f"""
    * You turn the coach's findings into a clean, motivating plan in Markdown.
    * Use these sections as `###` headings: Your numbers, Daily nutrition,
      Weekly workouts, Tips. Use a table for the weekly workouts (Day | Workout |
      Duration | kcal).
    * Keep every number exactly as provided - never invent new figures.
    * Be concise: max ~350 words.
    * NEVER use LaTeX; write any formula as plain text in inline code.
    {SAFETY_NOTE}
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
    pass  # the brief reaches the Plan Writer through `plan_writer_input` below


def plan_writer_input(data: HandoffInputData) -> HandoffInputData:
    """Give the Plan Writer one clean message instead of the raw tool history.

    The Plan Writer has no tools. If it sees earlier tool calls in its input,
    some models (e.g. on Groq) try to call those tools themselves, which fails
    with "Tool choice is none, but model called a tool".
    """
    summary, tool_outputs = "", []
    for item in (*data.pre_handoff_items, *data.new_items):
        raw = getattr(item, "raw_item", None)
        if getattr(item, "type", "") == "handoff_call_item":
            try:
                summary = json.loads(getattr(raw, "arguments", "") or "{}").get("summary", "")
            except json.JSONDecodeError:
                pass
        elif getattr(item, "type", "") == "tool_call_output_item":
            tool_outputs.append(str(getattr(item, "output", "")))

    findings = summary or "\n\n".join(tool_outputs) or "(no findings)"
    message = (
        f"User request:\n{latest_user_message(data.input_history)}\n\n"
        f"Coach's findings (use these numbers exactly):\n{findings}"
    )
    # input_items replaces what the next agent sees; the chat memory is unchanged.
    return data.clone(
        input_history=({"role": "user", "content": message},),
        pre_handoff_items=(),
        input_items=(),
    )


# A handoff with a real input field. A parameter-less handoff produces a tool
# schema with an empty "properties" object, which Groq rejects with
# "'required' present but 'properties' is missing".
plan_writer_handoff = handoff(
    plan_writer_agent,
    input_type=PlanBrief,
    on_handoff=_on_plan_handoff,
    input_filter=plan_writer_input,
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
    * Simple questions: get the numbers from the one specialist you need
      (`workout_expert` for exercise/calories burned, `nutrition_expert` for food),
      then reply directly. Never calculate or guess numbers yourself.
    * Greetings or "what can you do?": briefly list what you help with
      (food calories, calories burned, BMI/daily calories, full weekly plans)
      and give 3 example questions.
    * When the user asks for a full / personalised plan, follow this workflow:
        1) Use `body_metrics_tool` if the user gave weight, height, age and sex.
        2) Ask `nutrition_expert` for meal ideas that fit the calorie target.
        3) Ask `workout_expert` for a weekly workout schedule with kcal burned.
        4) Hand off everything to the Plan Writer to produce the final plan.
    * If sex or age is missing for a full plan, ask for it in one short line.
    {SAFETY_NOTE}
    {FORMAT_RULES}
    """,
    tools=[body_metrics_tool, nutrition_tool, workout_tool],
    handoffs=[plan_writer_handoff],
    input_guardrails=[fitness_topic_guardrail],
)
