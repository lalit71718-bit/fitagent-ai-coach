"""The Plan Writer handoff filter and history helpers (no API key required)."""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from agents import Agent, HandoffInputData  # noqa: E402
from agents.items import HandoffCallItem, ToolCallOutputItem  # noqa: E402
from openai.types.responses import ResponseFunctionToolCall  # noqa: E402

from coach.coaches import plan_writer_agent, plan_writer_input, wellness_coach  # noqa: E402
from coach.messages import latest_user_message  # noqa: E402

HISTORY = (
    {"role": "user", "content": "How many calories in oats?"},
    {"role": "assistant", "content": "About 389 kcal per 100 g."},
    {"type": "function_call", "name": "nutrition_expert", "arguments": "{}", "call_id": "c1"},
    {"role": "user", "content": [{"type": "input_text", "text": "Make me a weekly plan"}]},
)


def test_latest_user_message():
    assert latest_user_message(HISTORY) == "Make me a weekly plan"
    assert latest_user_message("plain text") == "plain text"
    assert latest_user_message(()) == ""


def _handoff_call(summary: str) -> HandoffCallItem:
    raw = ResponseFunctionToolCall(
        type="function_call",
        name="transfer_to_plan_writer",
        arguments=json.dumps({"summary": summary}),
        call_id="h1",
    )
    return HandoffCallItem(agent=wellness_coach, raw_item=raw)


def test_plan_writer_gets_one_clean_message():
    data = HandoffInputData(
        input_history=HISTORY,
        pre_handoff_items=(),
        new_items=(_handoff_call("TDEE 2100 kcal; target 1600 kcal"),),
    )
    out = plan_writer_input(data)

    assert len(out.input_history) == 1  # no tool calls left for the Plan Writer
    message = out.input_history[0]["content"]
    assert "Make me a weekly plan" in message
    assert "target 1600 kcal" in message
    assert out.input_items == ()  # next agent sees only the clean message
    assert out.new_items == data.new_items  # chat memory unchanged


def test_falls_back_to_tool_outputs_without_summary():
    output_item = ToolCallOutputItem(
        agent=wellness_coach,
        raw_item={"type": "function_call_output", "call_id": "c1", "output": "BMI 23.1"},
        output="BMI 23.1",
    )
    data = HandoffInputData(
        input_history=HISTORY, pre_handoff_items=(), new_items=(output_item,)
    )
    assert "BMI 23.1" in plan_writer_input(data).input_history[0]["content"]


def test_plan_writer_has_no_tools_and_handoff_is_filtered():
    assert isinstance(plan_writer_agent, Agent) and not plan_writer_agent.tools
    (h,) = wellness_coach.handoffs
    assert h.input_filter is plan_writer_input
    assert h.input_json_schema["properties"]  # Groq needs non-empty properties
