import sqlite3

from fastapi import APIRouter, Depends, HTTPException

from app.database import get_connection
from app.schemas import Gear, GearCreate, GearUpdate, WeightSummary
from app.services.weight import total_weight, weight_by_category

router = APIRouter(prefix="/gear", tags=["gear"])


@router.post("", response_model=Gear, status_code=201)
def create_gear(data: GearCreate, conn: sqlite3.Connection = Depends(get_connection)):
    cur = conn.execute(
        "INSERT INTO gear (name, category, weight_g, quantity) VALUES (?, ?, ?, ?)",
        (data.name, data.category, data.weight_g, data.quantity),
    )
    conn.commit()
    return {**data.model_dump(), "id": cur.lastrowid}

@router.post("/bulk", response_model=list[Gear], status_code=201)
def create_gear_bulk(
    items: list[GearCreate], conn: sqlite3.Connection = Depends(get_connection)
):
    result = []
    for data in items:
        cur = conn.execute(
            "INSERT INTO gear (name, category, weight_g, quantity) VALUES (?, ?, ?, ?)",
            (data.name, data.category, data.weight_g, data.quantity),
        )
        result.append({**data.model_dump(), "id": cur.lastrowid})
    conn.commit()
    return result

@router.get("", response_model=list[Gear])
def list_gear(conn: sqlite3.Connection = Depends(get_connection)):
    rows = conn.execute("SELECT * FROM gear ORDER BY category, name").fetchall()
    return [dict(r) for r in rows]


# 주의: /summary는 /{gear_id}보다 먼저 정의해야 함
@router.get("/summary", response_model=WeightSummary)
def weight_summary(conn: sqlite3.Connection = Depends(get_connection)):
    rows = [dict(r) for r in conn.execute("SELECT * FROM gear").fetchall()]
    total = total_weight(rows)
    return {
        "total_g": total,
        "total_kg": round(total / 1000, 2),
        "by_category_g": weight_by_category(rows),
    }


@router.get("/{gear_id}", response_model=Gear)
def get_gear(gear_id: int, conn: sqlite3.Connection = Depends(get_connection)):
    row = conn.execute("SELECT * FROM gear WHERE id = ?", (gear_id,)).fetchone()
    if row is None:
        raise HTTPException(404, "장비를 찾을 수 없습니다")
    return dict(row)


@router.patch("/{gear_id}", response_model=Gear)
def update_gear(
    gear_id: int, data: GearUpdate, conn: sqlite3.Connection = Depends(get_connection)
):
    row = conn.execute("SELECT * FROM gear WHERE id = ?", (gear_id,)).fetchone()
    if row is None:
        raise HTTPException(404, "장비를 찾을 수 없습니다")
    merged = {**dict(row), **data.model_dump(exclude_none=True)}
    conn.execute(
        "UPDATE gear SET name=?, category=?, weight_g=?, quantity=? WHERE id=?",
        (merged["name"], merged["category"], merged["weight_g"], merged["quantity"], gear_id),
    )
    conn.commit()
    return merged


@router.delete("/{gear_id}", status_code=204)
def delete_gear(gear_id: int, conn: sqlite3.Connection = Depends(get_connection)):
    cur = conn.execute("DELETE FROM gear WHERE id = ?", (gear_id,))
    conn.commit()
    if cur.rowcount == 0:
        raise HTTPException(404, "장비를 찾을 수 없습니다")
    
@router.post("/bulk-delete", status_code=204)
def delete_gear_bulk(ids: list[int], conn: sqlite3.Connection = Depends(get_connection)):
    conn.executemany("DELETE FROM gear WHERE id = ?", [(i,) for i in ids])
    conn.commit()

@router.delete("", status_code=204)
def delete_all_gear(conn: sqlite3.Connection = Depends(get_connection)):
    conn.execute("DELETE FROM gear")
    conn.commit()
