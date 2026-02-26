from typing import Annotated, TypedDict

from langgraph.graph import END, START, StateGraph

from services.nodes.evaluator import evaluate_groundedness
from services.nodes.intent import classify_intent
from services.nodes.planner import plan_research
from services.nodes.sql_executor import execute_sql
from services.nodes.synthesizer import synthesize
from services.nodes.vector_search import execute_vector_search


def _merge_lists(left: list, right: list) -> list:
    return left + right


class AgentState(TypedDict, total=False):
    query: str
    intent: str
    intent_reasoning: str
    research_plan: str
    sources: Annotated[list[dict], _merge_lists]
    steps: Annotated[list[dict], _merge_lists]
    answer: str
    groundedness_score: float
    is_grounded: bool
    eval_feedback: str
    eval_retry_count: int
    needs_retry: bool


def _route_after_plan(state: AgentState) -> list[str]:
    intent = state.get("intent", "hybrid")
    if intent == "sql":
        return ["execute_sql"]
    elif intent == "vector":
        return ["execute_vector_search"]
    else:
        return ["execute_sql", "execute_vector_search"]


def _route_after_eval(state: AgentState) -> str:
    if state.get("needs_retry", False):
        return "synthesize"
    return END


def build_graph() -> StateGraph:
    graph = StateGraph(AgentState)

    graph.add_node("classify_intent", classify_intent)
    graph.add_node("plan_research", plan_research)
    graph.add_node("execute_sql", execute_sql)
    graph.add_node("execute_vector_search", execute_vector_search)
    graph.add_node("synthesize", synthesize)
    graph.add_node("evaluate", evaluate_groundedness)

    graph.add_edge(START, "classify_intent")
    graph.add_edge("classify_intent", "plan_research")

    graph.add_conditional_edges(
        "plan_research",
        _route_after_plan,
        ["execute_sql", "execute_vector_search"],
    )

    graph.add_edge("execute_sql", "synthesize")
    graph.add_edge("execute_vector_search", "synthesize")
    graph.add_edge("synthesize", "evaluate")

    graph.add_conditional_edges(
        "evaluate",
        _route_after_eval,
        {"synthesize": "synthesize", END: END},
    )

    return graph.compile()


agent = build_graph()
