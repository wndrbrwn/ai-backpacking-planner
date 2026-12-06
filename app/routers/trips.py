import sqlite3

from fastapi import APIRouter, Depends, HTTPException, Query
from app.schemas import FoodPlan, PackSummary, Trip, TripCreate, TripUpdate, WaterPlan
from app.services.pack import pack_summary
from app.services.weight import total_weight
from app.services.food import food_plan
from app.services.water import water_plan
from app.database import get_conn


router = APIRouter(prefix="/trips", tags=["trips"])


@router.post("", response_model=Trip, status_code=201)
def create_trip(data: TripCreate, conn: sqlite3.Connection = Depends(get_conn)):
    cur = conn.execute(
        "INSERT INTO trips (name, course, days, people, season, water_sources) "
        "VALUES (?, ?, ?, ?, ?, ?)",
        (data.name, data.course, data.days, data.people, data.season, data.water_sources),
    )
    conn.commit()
    return {**data.model_dump(), "id": cur.lastrowid}


@router.get("", response_model=list[Trip])
def list_trips(conn: sqlite3.Connection = Depends(get_conn)):
    rows = conn.execute("SELECT * FROM trips ORDER BY id DESC").fetchall()
    return [dict(r) for r in rows]


@router.get("/{trip_id}", response_model=Trip)
def get_trip(trip_id: int, conn: sqlite3.Connection = Depends(get_conn)):
    row = conn.execute("SELECT * FROM trips WHERE id = ?", (trip_id,)).fetchone()
    if row is None:
        raise HTTPException(404, "여행을 찾을 수 없습니다")
    return dict(row)


@router.patch("/{trip_id}", response_model=Trip)
def update_trip(
    trip_id: int, data: TripUpdate, conn: sqlite3.Connection = Depends(get_conn)
):
    row = conn.execute("SELECT * FROM trips WHERE id = ?", (trip_id,)).fetchone()
    if row is None:
        raise HTTPException(404, "여행을 찾을 수 없습니다")
    m = {**dict(row), **data.model_dump(exclude_none=True)}
    conn.execute(
        "UPDATE trips SET name=?, course=?, days=?, people=?, season=?, water_sources=? "
        "WHERE id=?",
        (m["name"], m["course"], m["days"], m["people"], m["season"], m["water_sources"], trip_id),
    )
    conn.commit()
    return m


@router.delete("/{trip_id}", status_code=204)
def delete_trip(trip_id: int, conn: sqlite3.Connection = Depends(get_conn)):
    cur = conn.execute("DELETE FROM trips WHERE id = ?", (trip_id,))
    conn.commit()
    if cur.rowcount == 0:
        raise HTTPException(404, "여행을 찾을 수 없습니다")
    
@router.get("/{trip_id}/food", response_model=FoodPlan)
def trip_food(
    trip_id: int,
    emergency_days: int = Query(1, ge=0, le=3),
    conn: sqlite3.Connection = Depends(get_conn),
):
    row = conn.execute("SELECT * FROM trips WHERE id = ?", (trip_id,)).fetchone()
    if row is None:
        raise HTTPException(404, "여행을 찾을 수 없습니다")
    return food_plan(row["days"], row["people"], row["season"], emergency_days)

@router.get("/{trip_id}/water", response_model=WaterPlan)
def trip_water(trip_id: int, conn: sqlite3.Connection = Depends(get_conn)):
    row = conn.execute("SELECT * FROM trips WHERE id = ?", (trip_id,)).fetchone()
    if row is None:
        raise HTTPException(404, "여행을 찾을 수 없습니다")
    has_source = bool(row["water_sources"].strip())
    return water_plan(row["days"], row["people"], row["season"], has_source)


@router.get("/{trip_id}/pack-summary", response_model=PackSummary)
def trip_pack_summary(
    trip_id: int,
    emergency_days: int = Query(1, ge=0, le=3),
    conn: sqlite3.Connection = Depends(get_conn),
):
    row = conn.execute("SELECT * FROM trips WHERE id = ?", (trip_id,)).fetchone()
    if row is None:
        raise HTTPException(404, "여행을 찾을 수 없습니다")

    gear_rows = [dict(r) for r in conn.execute("SELECT * FROM gear").fetchall()]
    gear_g = total_weight(gear_rows)

    food = food_plan(row["days"], row["people"], row["season"], emergency_days)
    food_g = food["per_person_per_day_g"] * food["planned_days"]  # 1인분

    has_source = bool(row["water_sources"].strip())
    water = water_plan(row["days"], row["people"], row["season"], has_source)
    water_g = round(water["carry_l_per_person"] * 1000)  # 1인분

    return pack_summary(gear_g, food_g, water_g)