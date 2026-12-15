import sqlite3

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from app.database import get_connection
from app.services import checklist_store

router = APIRouter(tags=["checklist"])


class CheckUpdate(BaseModel):
    checked: bool


@router.get("/trips/{trip_id}/checklist")
def get_checklist(
    trip_id: int,
    conn: sqlite3.Connection = Depends(get_connection)
):
    trip = conn.execute(
        "SELECT id FROM trips WHERE id = ?", (trip_id,)
    ).fetchone()

    if trip is None:
        raise HTTPException(status_code=404, detail="Trip not found")

    return {
        "trip_id": trip_id,
        "items": checklist_store.list_items(conn, trip_id),
        "progress": checklist_store.progress(conn, trip_id),
    }


@router.patch("/checklist/items/{item_id}")
def update_check(
    item_id: int,
    body: CheckUpdate,
    conn: sqlite3.Connection = Depends(get_connection)
):
    updated = checklist_store.set_checked(conn, item_id, body.checked)

    if not updated:
        raise HTTPException(status_code=404, detail="Checklist item not found")

    return {"id": item_id, "checked": body.checked}