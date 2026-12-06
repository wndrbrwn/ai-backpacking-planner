from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.services.llm import LLMError, chat

router = APIRouter(prefix="/ai", tags=["ai"])


class PingRequest(BaseModel):
    message: str = "백패킹 준비에서 가장 중요한 것 한 가지만 한 문장으로 알려줘."


@router.post("/ping")
def ping(data: PingRequest):
    try:
        reply = chat([{"role": "user", "content": data.message}])
    except LLMError as e:
        raise HTTPException(502, str(e))
    return {"reply": reply}