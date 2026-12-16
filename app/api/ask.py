from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import StreamingResponse
from app.rag.streaming import generate_stream
from app.core.auth import get_current_user
from pydantic import BaseModel

router = APIRouter()

class ChatRequest(BaseModel):
    query: str

@router.post("/chat")
async def chat(
        request: ChatRequest,
        user_id: str = Depends(get_current_user)
):
    if not request.query.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Query cannot be empty"
        )
    return StreamingResponse(
        generate_stream(query=request.query, user_id=user_id),
        media_type="text/event-stream"
    )
