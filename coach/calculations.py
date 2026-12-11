"""Pure, deterministic health calculations.

LLMs are bad at arithmetic, so the agents call these functions instead of
"guessing" numbers. They have no external dependencies and are unit-tested.
"""

ACTIVITY_FACTORS = {
    "sedentary": 1.2,  # little or no exercise
    "light": 1.375,  # 1-3 days/week
    "moderate": 1.55,  # 3-5 days/week
    "active": 1.725,  # 6-7 days/week
    "very_active": 1.9,  # hard exercise + physical job
}

GOAL_ADJUSTMENTS = {
    "lose": -500,  # ~0.5 kg per week
    "maintain": 0,
    "gain": 300,  # lean bulk
}


def bmi(weight_kg: float, height_cm: float) -> float:
    """Body Mass Index, rounded to 1 decimal."""
    if weight_kg <= 0 or height_cm <= 0:
        raise ValueError("weight and height must be positive")
    height_m = height_cm / 100
    return round(weight_kg / (height_m**2), 1)


def bmi_category(value: float) -> str:
    """WHO adult BMI category."""
    if value < 18.5:
        return "Underweight"
    if value < 25:
        return "Normal weight"
    if value < 30:
        return "Overweight"
    return "Obese"


def bmr(weight_kg: float, height_cm: float, age: int, sex: str) -> float:
    """Basal Metabolic Rate (kcal/day) using the Mifflin-St Jeor equation."""
    if weight_kg <= 0 or height_cm <= 0 or age <= 0:
        raise ValueError("weight, height and age must be positive")
    sex = sex.strip().lower()
    if sex in ("male", "m", "man"):
        offset = 5
    elif sex in ("female", "f", "woman"):
        offset = -161
    else:
        raise ValueError("sex must be 'male' or 'female'")
    return round(10 * weight_kg + 6.25 * height_cm - 5 * age + offset, 0)


def tdee(bmr_value: float, activity_level: str) -> float:
    """Total Daily Energy Expenditure = BMR x activity factor."""
    key = activity_level.strip().lower().replace(" ", "_")
    if key not in ACTIVITY_FACTORS:
        raise ValueError(f"activity_level must be one of {sorted(ACTIVITY_FACTORS)}")
    return round(bmr_value * ACTIVITY_FACTORS[key], 0)


def daily_calorie_target(tdee_value: float, goal: str) -> float:
    """Calorie target for a goal: 'lose', 'maintain' or 'gain'."""
    key = goal.strip().lower()
    if key not in GOAL_ADJUSTMENTS:
        raise ValueError(f"goal must be one of {sorted(GOAL_ADJUSTMENTS)}")
    return tdee_value + GOAL_ADJUSTMENTS[key]


def calories_burned(met: float, weight_kg: float, minutes: float) -> float:
    """Calories burned for an activity: MET x 3.5 x kg / 200 per minute."""
    if met <= 0 or weight_kg <= 0 or minutes <= 0:
        raise ValueError("met, weight and minutes must be positive")
    return round(met * 3.5 * weight_kg / 200 * minutes, 0)


def portion_calories(calories_per_100g: float, grams: float) -> float:
    """Calories for a given portion size."""
    if calories_per_100g < 0 or grams <= 0:
        raise ValueError("calories must be >= 0 and grams positive")
    return round(calories_per_100g * grams / 100, 0)
