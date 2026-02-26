import json

from config import VECTOR_TOP_K
from db.vector_db import query_chunks


def execute_vector_search(state: dict) -> dict:
    plan_steps = json.loads(state.get("research_plan", "{}")).get("steps", [])
    vector_descriptions = [
        s["description"] for s in plan_steps if s.get("tool") == "vector_search"
    ]
    search_query = " ".join(vector_descriptions) if vector_descriptions else state["query"]

    results = query_chunks(search_query, top_k=VECTOR_TOP_K)

    formatted_results = [
        {
            "text": r["text"],
            "distance": r["distance"],
            "metadata": r["metadata"],
        }
        for r in results
    ]

    vector_source = {
        "type": "vector",
        "query": search_query,
        "results": formatted_results,
    }

    top_snippet = formatted_results[0]["text"][:120] + "..." if formatted_results else "No results"
    step = {
        "type": "vector_search",
        "title": "Vector Search",
        "thought": f"Searching documents for: {search_query}",
        "tool_call": {
            "query": search_query,
            "num_results": len(formatted_results),
            "top_result": top_snippet,
        },
    }

    existing_sources = state.get("sources", [])
    return {
        "sources": existing_sources + [vector_source],
        "steps": [step],
    }
