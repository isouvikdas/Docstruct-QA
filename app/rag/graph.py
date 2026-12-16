from sqlalchemy.exc import SQLAlchemyError
from typing_extensions import TypedDict
from langgraph.graph import StateGraph, START, END

from app.rag.retriever import search_invoices
from app.rag.llm import grade_relevance, rewrite_query


class State(TypedDict):
    original_query: str
    search_query: str
    user_id: str
    doc_id: str | None
    file_name: str | None
    chunks: list[str]
    attempts: int
    relevant: bool


async def retrieve_node(state: State) -> dict:
    try:
        chunks = await search_invoices(state['search_query'], filename=state['file_name'], user_id=state['user_id'])
        return {"chunks": chunks}
    except SQLAlchemyError:
        raise


async def grade_node(state: State) -> dict:
    try:
        relevant = await grade_relevance(state["search_query"], state["chunks"])
        return {"relevant": relevant}
    except Exception:
        raise


async def rewrite_node(state: State) -> dict:
    try:
        new_query = await rewrite_query(state["original_query"], state["search_query"])
        return {"search_query": new_query, "attempts": state["attempts"] + 1}
    except Exception:
        raise


def route(state: State) -> str:
    if state["relevant"] or state["attempts"] > 2:
        return "done"
    return "rewrite"


graph_builder = StateGraph(State)
graph_builder.add_node("retrieve", retrieve_node)
graph_builder.add_node("grade", grade_node)
graph_builder.add_node("rewrite", rewrite_node)
graph_builder.add_edge(START, "retrieve")
graph_builder.add_edge("retrieve", "grade")
graph_builder.add_conditional_edges("grade", route, {"done": END, "rewrite": "rewrite"})
graph_builder.add_edge("rewrite", "retrieve")

graph = graph_builder.compile()
