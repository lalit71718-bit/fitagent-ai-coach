"""Function tools the agents can call.

Each tool's docstring becomes the description the LLM sees, so keep them clear.
"""

from agents import function_tool

from coach import calculations as calc
from coach import knowledge


@function_tool
def calorie_lookup_tool(query: str, max_results: int = 3) -> str:
    """
    Look up calories per 100 g for a single food item (not a whole meal) in the
    nutrition database.

    Args:
        query: The food item to look up, e.g. "banana" or "boiled egg".
        max_results: How many close matches to return.
    """
    matches = knowledge.search_foods(query, max_results)
    if not matches:
        return f"No nutrition information found for: {query}"
    lines = [
        f"{m['food_item'].title()} ({m['food_category']}): "
        f"{m['calories_per_100g']} kcal per 100g"
        for m in matches
    ]
    return "Nutrition information:\n" + "\n".join(lines)


@function_tool
def exercise_lookup_tool(query: str, max_results: int = 3) -> str:
    """
    Look up the MET (intensity) value of a physical activity in the exercise
    database. Use the MET with `calories_burned_tool`.

    Args:
        query: The activity, e.g. "running", "yoga", "cycling fast".
        max_results: How many close matches to return.
    """
    matches = knowledge.search_exercises(query, max_results)
    if not matches:
        return f"No exercise information found for: {query}"
    lines = [
        f"{m['activity']} [{m['category']}, {m['intensity']}]: MET {m['met']}"
        for m in matches
    ]
    return "Exercise information:\n" + "\n".join(lines)


@function_tool
def calories_burned_tool(met: float, weight_kg: float, minutes: float) -> str:
    """
    Calculate calories burned for an activity.

    Args:
        met: The MET value of the activity (from exercise_lookup_tool).
        weight_kg: Body weight in kilograms.
        minutes: Duration of the activity in minutes.
    """
    try:
        kcal = calc.calories_burned(met, weight_kg, minutes)
    except ValueError as e:
        return f"Error: {e}"
    return f"About {kcal:.0f} kcal burned ({minutes:g} min at MET {met:g}, {weight_kg:g} kg)."


@function_tool
def portion_calories_tool(calories_per_100g: float, grams: float) -> str:
    """
    Calculate calories for a portion size.

    Args:
        calories_per_100g: Calories per 100 g (from calorie_lookup_tool).
        grams: Portion size in grams.
    """
    try:
        kcal = calc.portion_calories(calories_per_100g, grams)
    except ValueError as e:
        return f"Error: {e}"
    return f"{grams:g} g = {kcal:.0f} kcal"


@function_tool
def body_metrics_tool(
    weight_kg: float,
    height_cm: float,
    age: int,
    sex: str,
    activity_level: str = "moderate",
    goal: str = "maintain",
) -> str:
    """
    Calculate BMI, BMR, TDEE and a daily calorie target for a person.

    Args:
        weight_kg: Body weight in kilograms.
        height_cm: Height in centimetres.
        age: Age in years.
        sex: "male" or "female".
        activity_level: sedentary, light, moderate, active or very_active.
        goal: lose, maintain or gain.
    """
    try:
        bmi_value = calc.bmi(weight_kg, height_cm)
        bmr_value = calc.bmr(weight_kg, height_cm, age, sex)
        tdee_value = calc.tdee(bmr_value, activity_level)
        target = calc.daily_calorie_target(tdee_value, goal)
    except ValueError as e:
        return f"Error: {e}"
    return (
        f"BMI: {bmi_value} ({calc.bmi_category(bmi_value)})\n"
        f"BMR: {bmr_value:.0f} kcal/day\n"
        f"TDEE ({activity_level}): {tdee_value:.0f} kcal/day\n"
        f"Daily target to {goal}: {target:.0f} kcal/day"
    )


ALL_TOOLS = [
    calorie_lookup_tool,
    exercise_lookup_tool,
    calories_burned_tool,
    portion_calories_tool,
    body_metrics_tool,
]
