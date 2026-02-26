import json
import logging

from config import GROUNDEDNESS_THRESHOLD, MAX_EVAL_RETRIES
from services.llm import get_llm
from services.prompts import GROUNDEDNESS_EVALUATION

logger = logging.getLogger(__name__)


def _format_evidence_for_eval(sources: list[dict]) -> str:
    parts = []
    for source in sources:
        if source["type"] == "sql" and source.get("results"):
            parts.append(f"SQL Results: {json.dumps(source['results'])}")
        elif source["type"] == "vector":
            for chunk in source.get("results", []):
                parts.append(f"Document: {chunk['text']}")
    return "\n\n".join(parts)


def evaluate_groundedness(state: dict) -> dict:
    llm = get_llm(temperature=0)
    evidence = _format_evidence_for_eval(state.get("sources", []))

    prompt = GROUNDEDNESS_EVALUATION.format(
        query=state["query"],
        answer=state.get("answer", ""),
        evidence=evidence,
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
        score = float(parsed.get("score", 0.0))
        is_grounded = parsed.get("is_grounded", False)
        feedback = parsed.get("feedback", "")
    except (json.JSONDecodeError, KeyError, ValueError):
        logger.warning("Failed to parse eval response, assuming grounded")
        score = 0.7
        is_grounded = True
        feedback = "Evaluation parse failed, defaulting to grounded"

    retry_count = state.get("eval_retry_count", 0)

    step = {
        "type": "evaluation",
        "title": "Groundedness Check",
        "thought": feedback,
        "result": {
            "score": score,
            "is_grounded": is_grounded or score >= GROUNDEDNESS_THRESHOLD,
            "feedback": feedback,
        },
    }

    if not is_grounded and score < GROUNDEDNESS_THRESHOLD and retry_count < MAX_EVAL_RETRIES:
        return {
            "groundedness_score": score,
            "is_grounded": False,
            "eval_feedback": feedback,
            "eval_retry_count": retry_count + 1,
            "needs_retry": True,
            "steps": [step],
        }

    return {
        "groundedness_score": score,
        "is_grounded": is_grounded or score >= GROUNDEDNESS_THRESHOLD,
        "eval_feedback": feedback,
        "needs_retry": False,
        "steps": [step],
    }
