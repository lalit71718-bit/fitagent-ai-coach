"""Unit tests for the deterministic calculators (no API key required)."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from coach import calculations as calc  # noqa: E402


def test_bmi():
    assert calc.bmi(70, 175) == 22.9
    assert calc.bmi_category(22.9) == "Normal weight"
    assert calc.bmi_category(17) == "Underweight"
    assert calc.bmi_category(27) == "Overweight"
    assert calc.bmi_category(31) == "Obese"


def test_bmr_mifflin_st_jeor():
    # 10*70 + 6.25*175 - 5*30 + 5 = 1648.75
    assert calc.bmr(70, 175, 30, "male") == 1649
    # 10*60 + 6.25*165 - 5*25 - 161 = 1345.25
    assert calc.bmr(60, 165, 25, "Female") == 1345


def test_tdee_and_target():
    tdee = calc.tdee(1649, "moderate")
    assert tdee == round(1649 * 1.55)
    assert calc.daily_calorie_target(tdee, "lose") == tdee - 500
    assert calc.daily_calorie_target(tdee, "gain") == tdee + 300
    assert calc.tdee(1500, "very active") == round(1500 * 1.9)


def test_calories_burned():
    # running MET 9.8, 70 kg, 30 min -> 9.8*3.5*70/200*30 = 360.15
    assert calc.calories_burned(9.8, 70, 30) == 360


def test_portion_calories():
    assert calc.portion_calories(89, 120) == 107


@pytest.mark.parametrize(
    "func,args",
    [
        (calc.bmi, (0, 170)),
        (calc.bmr, (70, 175, 30, "robot")),
        (calc.tdee, (1500, "couch")),
        (calc.daily_calorie_target, (2000, "bulk")),
        (calc.calories_burned, (5, 70, -1)),
        (calc.portion_calories, (100, 0)),
    ],
)
def test_invalid_input_raises(func, args):
    with pytest.raises(ValueError):
        func(*args)
