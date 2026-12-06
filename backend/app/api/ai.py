from email import message

from fastapi.responses import StreamingResponse
from app.database import get_db
import json

from fastapi import APIRouter, Depends
from requests import Session
from app.common.response import Response
from app.dependencies.auth import get_current_user
from app.model.user import User
from app.schemas.ai import ChatMessage, ChatRequest
from app.service import agent_service, ai_service

router = APIRouter(prefix="/ai", tags=["ai"])


@router.post("/chat")
def chat(
    data: ChatRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    content = agent_service.run_agent(db, current_user, data)
    return Response.success(data=ChatMessage(role="assistant", content=content))


@router.post("/chat/stream")
async def chat_stream(
    data: ChatRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    async def event_gen():
        async for event in agent_service.stream_agent(db, current_user, data):
            yield f"data:{json.dumps(event, ensure_ascii=False)}\n\n"

    return StreamingResponse(
        event_gen(),
        media_type="text/event-stream",  # 告诉浏览器返回的是SSE
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",  # nginx配置，避免整段吐出
        },
    )
