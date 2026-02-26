import json

from services.llm import get_llm
from services.prompts import SYNTHESIS


def _format_evidence(sources: list[dict]) -> str:
    parts = []
    for i, source in enumerate(sources, 1):
        if source["type"] == "sql":
            parts.append(f"[Source {i} - SQL Query]\nQuery: {source['query']}")
            if source.get("error"):
                parts.append(f"Error: {source['error']}")
            elif source.get("results"):
                parts.append(f"Results: {json.dumps(source['results'], indent=2)}")
            else:
                parts.append("Results: No rows returned")
        elif source["type"] == "vector":
            parts.append(f"[Source {i} - Document Search]")
            for j, chunk in enumerate(source.get("results", []), 1):
                parts.append(f"  Chunk {j} (distance: {chunk['distance']:.4f}):\n  {chunk['text']}")
    return "\n\n".join(parts)


def synthesize(state: dict) -> dict:
    llm = get_llm(temperature=0.1)
    evidence = _format_evidence(state.get("sources", []))
    eval_feedback = state.get("eval_feedback", "")

    query = state["query"]
    if eval_feedback:
        query = f"{query}\n\nPrevious attempt feedback: {eval_feedback}. Please address this."

    prompt = SYNTHESIS.format(query=query, evidence=evidence)
    response = llm.invoke(prompt)

    source_types = [s["type"] for s in state.get("sources", [])]
    step = {
        "type": "synthesis",
        "title": "Synthesizing Answer",
        "thought": f"Combining evidence from {', '.join(source_types)} sources into a coherent answer",
    }

    return {
        "answer": response.content.strip(),
        "steps": [step],
    }
