from fastapi import Depends
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_core.tools import tool
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
import uuid
import logging

from app.config import settings
from app.core.db import get_db, vector_store

logger = logging.getLogger(__name__)

async def search_invoices(query: str,
                          filename: str = None,
                          document_id: str = None,
                          user_id: str = None) -> str:
    """Search related invoices and save matching chunks to the agent filesystem.

    Args:
        query: Natural language search query.
        filename: Name of the invoice file (pass the filename only if it's provided in the query)
        document_id: Document ID (pass the document_id only if it's provided in the query)
        user_id: User ID

    Returns:
        File paths where retrieved chunks were saved under /retrieved/.
    """
    filters = {"user_id": str(user_id)}

    if document_id:
        filters['document_id'] = str(document_id)
    elif not document_id and filename:
        filters["filename"] = filename

    retrieved_docs = await vector_store.asimilarity_search(
        query=query,
        k=4,
        filter=filters,
    )
    if not retrieved_docs:
        return "No relevant invoice chunks found."
    batch_id = uuid.uuid4().hex[:8]
    uploads: list[tuple[str, bytes]] = []
    saved_paths: list[str] = []

    for index, doc in enumerate(retrieved_docs, start=1):
        path = f"/retrieved/{batch_id}/chunk_{index}.md"
        content = (
            f"# user_id: {doc.metadata.get('user_id', 'unknown')}\n\n"
            f"# document_id: {doc.metadata.get('document_id', 'unknown')}\n\n"
            f"# filename: {doc.metadata.get('filename', 'unknown')}\n\n"
            f"content: {doc.page_content}"
        )
        uploads.append((path, content.encode("utf-8")))
        saved_paths.append(path)

    # backend.upload_files(uploads)
    logger.info("TOOL EXECUTED")
    return (
            f"Saved {len(saved_paths)} invoice chunks:\n"
            + "\n".join(saved_paths)
            + f"\n {uploads}"
    )