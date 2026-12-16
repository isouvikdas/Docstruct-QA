import asyncio
import time
import logging
import json
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_google_genai.chat_models import GoogleAPIError

from app.rag.llm import QA_INSTRUCTIONS, model
from app.rag.graph import graph

from sqlalchemy.exc import SQLAlchemyError


logger = logging.getLogger(__name__)


def sse_event(event: str, data: str) -> str:
    return f"event: {event}\ndata: {json.dumps(data)}\n\n"


def build_human_message(query: str, invoices: str = "") -> HumanMessage:
    return (
        HumanMessage(
            f"""Relevant invoice information: <invoice_context> {invoices} </invoice_context> User Question: {query}""")
    )

async def generate_stream(query: str, user_id: str):
    start_time = time.perf_counter()
    time_to_first_token = None
    try:
        initial_state = {
            "original_query": query,
            "search_query": query,
            "user_id": user_id,
            "doc_id": None,
            "file_name": None,
            "chunks": [],
            "attempts": 0,
            "relevant": False
        }

        final_state = await graph.ainvoke(initial_state)
        invoices = final_state["chunks"]
        logger.info(
            f"Retrieval completed for user_id: {user_id}, "
            f"attempts: {final_state['attempts']}, "
            f"relevant: {final_state['relevant']}"
        )
        logger.info(f"Searched invoices for user_id: {user_id} --> [{invoices}], query: {query}")
        if not final_state["relevant"]:
            yield sse_event("error", "The retrieved invoice chunks were not relevant to the query.")
            return
        async for chunk in model.astream(
                [SystemMessage(QA_INSTRUCTIONS), build_human_message(query, invoices if invoices else "")]):
            content = chunk.content
            if content:
                if not time_to_first_token:
                    time_to_first_token = time.perf_counter() - start_time
                    logger.info(f"Time to first token: {time_to_first_token:.2f} seconds")
                yield sse_event("token", content)
        yield sse_event("done", "Completed")
        return
    except GoogleAPIError:
        logger.exception("LLM streaming failed")
        # The HTTP response has already started.
        # Send an application-level error instead.
        yield sse_event('error', "Unable to complete the response")
        return
    except asyncio.CancelledError:
        logger.info("Client disconnected. Cancelling geminin stream")
        raise
    except SQLAlchemyError:
        logger.exception("Database error during invoice search")
        yield sse_event('error', "Unable to search invoices")
        return
    except Exception:
        logger.exception("Unexpected error during invoice search")
        yield sse_event("error", "Something went wrong")
        return
    finally:
        logger.debug("Streaming generator finished.")
