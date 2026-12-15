import sqlite3
from contextlib import contextmanager
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from app.database import get_connection
from app.schemas import AIChecklist
from app.services.ai_checklist import generate_checklist
from app.services.llm import LLMError, chat
from app.services.trip_context import build_context
from app.services import checklist_store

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


@router.post("/trips/{trip_id}/checklist")
def trip_checklist(trip_id: int, conn: sqlite3.Connection = Depends(get_connection)):
    row = conn.execute("SELECT * FROM trips WHERE id = ?", (trip_id,)).fetchone()
    if row is None:
        raise HTTPException(404, "여행을 찾을 수 없습니다")

    gear_rows = [dict(r) for r in conn.execute("SELECT * FROM gear").fetchall()]
    ctx = build_context(dict(row), gear_rows)

    try:
        result = generate_checklist(ctx)

        items = [item.model_dump() for item in result.missing_items]

        conn = get_connection()
        try:
            with contextmanager(get_connection)() as conn:
                checklist_store.replace_items(conn, trip_id, items)
                saved = checklist_store.list_items(conn, trip_id)
                prog = checklist_store.progress(conn, trip_id)

        finally:
            conn.close()

        return {
            "trip_id": trip_id,
            "items": saved,
            "progress": prog
        }

    except LLMError as e:
        raise HTTPException(502, str(e))