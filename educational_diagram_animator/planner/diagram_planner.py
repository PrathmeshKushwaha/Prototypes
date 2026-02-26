import json
from planner.prompts import SYSTEM_PROMPT
from planner.schema import validate_diagram_json


def build_user_prompt(user_prompt: str) -> str:
    return f"""
Concept:
{user_prompt}

Generate the diagram JSON now.
"""


def generate_diagram_json(llm_client, user_prompt: str):
    response = llm_client.generate(
        system_prompt=SYSTEM_PROMPT,
        user_prompt=build_user_prompt(user_prompt),
        temperature=0.2
    )

    raw_text = response.strip()

    data = json.loads(raw_text)
    validate_diagram_json(data)

    return data
