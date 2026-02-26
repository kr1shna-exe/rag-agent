import json

from db.sqlite_db import TABLE_SCHEMA_DESCRIPTION
from services.llm import get_llm
from services.prompts import INTENT_CLASSIFICATION


def classify_intent(state: dict) -> dict:
    llm = get_llm(temperature=0)
    prompt = INTENT_CLASSIFICATION.format(
        schema_description=TABLE_SCHEMA_DESCRIPTION,
        query=state["query"],
    )
    response = llm.invoke(prompt)
    content = response.content.strip()

    if content.startswith("```"):
        content = content.split("\n", 1)[1] if "\n" in content else content[3:]
        if content.endswith("```"):
            content = content[:-3]
        content = content.strip()

    try:
        parsed = json.loads(content)
        intent = parsed.get("intent", "hybrid")
        reasoning = parsed.get("reasoning", "")
    except (json.JSONDecodeError, KeyError):
        intent = "hybrid"
        reasoning = "Failed to parse intent, defaulting to hybrid"

    if intent not in ("sql", "vector", "hybrid"):
        intent = "hybrid"

    step = {
        "type": "intent",
        "title": "Intent Classification",
        "thought": reasoning,
        "result": {"intent": intent, "reasoning": reasoning},
    }

    return {
        "intent": intent,
        "intent_reasoning": reasoning,
        "steps": [step],
    }
