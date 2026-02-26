import json

from db.sqlite_db import TABLE_SCHEMA_DESCRIPTION
from services.llm import get_llm
from services.prompts import RESEARCH_PLANNER


def plan_research(state: dict) -> dict:
    llm = get_llm(temperature=0)
    prompt = RESEARCH_PLANNER.format(
        intent=state["intent"],
        query=state["query"],
        schema_description=TABLE_SCHEMA_DESCRIPTION,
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
        plan_steps = parsed.get("steps", [])
    except (json.JSONDecodeError, KeyError):
        if state["intent"] == "sql":
            plan_steps = [{"tool": "sql_query", "description": state["query"]}]
        elif state["intent"] == "vector":
            plan_steps = [{"tool": "vector_search", "description": state["query"]}]
        else:
            plan_steps = [
                {"tool": "sql_query", "description": state["query"]},
                {"tool": "vector_search", "description": state["query"]},
            ]

    research_plan = json.dumps({"steps": plan_steps}, indent=2)

    tools_planned = ", ".join(s.get("tool", "unknown") for s in plan_steps)
    descriptions = "; ".join(s.get("description", "") for s in plan_steps)

    step = {
        "type": "plan",
        "title": "Research Plan",
        "thought": f"Planning to use [{tools_planned}]: {descriptions}",
        "result": {"steps": plan_steps},
    }

    return {
        "research_plan": research_plan,
        "steps": [step],
    }
