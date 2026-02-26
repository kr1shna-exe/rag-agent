import json
import logging

from db.sqlite_db import TABLE_SCHEMA_DESCRIPTION, execute_readonly_query
from services.llm import get_llm
from services.prompts import SQL_GENERATION

logger = logging.getLogger(__name__)


def execute_sql(state: dict) -> dict:
    llm = get_llm(temperature=0)

    plan_steps = json.loads(state.get("research_plan", "{}")).get("steps", [])
    sql_descriptions = [
        s["description"] for s in plan_steps if s.get("tool") == "sql_query"
    ]
    query_context = "; ".join(sql_descriptions) if sql_descriptions else state["query"]

    prompt = SQL_GENERATION.format(
        schema_description=TABLE_SCHEMA_DESCRIPTION,
        query=query_context,
    )
    response = llm.invoke(prompt)
    generated_sql = response.content.strip()

    if generated_sql.startswith("```"):
        generated_sql = generated_sql.split("\n", 1)[1] if "\n" in generated_sql else generated_sql[3:]
        if generated_sql.endswith("```"):
            generated_sql = generated_sql[:-3]
        generated_sql = generated_sql.strip()

    # Safety: if LLM returned multiple statements, take just the first one
    if ";" in generated_sql:
        parts = [p.strip() for p in generated_sql.split(";") if p.strip()]
        if len(parts) > 1:
            logger.warning("LLM generated %d SQL statements, using first only", len(parts))
            generated_sql = parts[0]

    try:
        results = execute_readonly_query(generated_sql)
        sql_source = {
            "type": "sql",
            "query": generated_sql,
            "results": results,
        }
        error = None
    except Exception as e:
        logger.error("SQL execution failed: %s", e)
        results = []
        error = str(e)
        sql_source = {
            "type": "sql",
            "query": generated_sql,
            "results": [],
            "error": error,
        }

    step = {
        "type": "sql_execution",
        "title": "SQL Execution",
        "thought": f"Generated and executed SQL query for: {query_context}",
        "tool_call": {
            "sql": generated_sql,
            "results": results,
            "error": error,
        },
    }

    existing_sources = state.get("sources", [])
    return {
        "sources": existing_sources + [sql_source],
        "steps": [step],
    }
