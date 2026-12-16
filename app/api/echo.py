from fastapi import APIRouter, Depends
from app.schema import EchoRequest
from app.core.auth import get_current_user

router = APIRouter()


@router.post("/echo")
async def echo(request: EchoRequest, user_id: str = Depends(get_current_user)):
    return {
        'user_id': user_id,
        'message': request.query
    }
