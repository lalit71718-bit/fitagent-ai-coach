"""The guardrail's text verdict parser (no API key required)."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from coach.guardrails import parse_verdict  # noqa: E402


@pytest.mark.parametrize(
    "text,on_topic",
    [
        ("ON_TOPIC: asks about calories", True),
        ("OFF_TOPIC: asks for Python code", False),
        ("off_topic: homework", False),
        ("OFF TOPIC: politics", False),
        ("  ON_TOPIC  ", True),
        ("Sure! This is about food.", True),  # unclear -> fail open
        ("", True),
    ],
)
def test_parse_verdict(text, on_topic):
    assert parse_verdict(text).on_topic is on_topic


def test_reason_is_kept():
    assert parse_verdict("OFF_TOPIC: asks for code").reason == "asks for code"
