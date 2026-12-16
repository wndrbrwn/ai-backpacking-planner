import sqlite3
from datetime import date
from fastapi import APIRouter, Depends, HTTPException, Query
from app.schemas import FoodPlan, PackSummary, Trip, TripCreate, TripUpdate, WaterPlan
from app.services.pack import pack_summary
from app.services.weight import total_weight
from app.services.food import food_plan
from app.services.water import water_plan
from app.database import get_connection

def get_season(month: int) -> str:
    if month in (3, 4, 5):
        return "spring"
    if month in (6, 7, 8):
        return "summer"
    if month in (9, 10, 11):
        return "autumn"
    return "winter"

router = APIRouter(prefix="/trips", tags=["trips"])


@router.post("", response_model=Trip, status_code=201)
def create_trip(data: TripCreate, conn: sqlite3.Connection = Depends(get_connection)):

    if data.start_date and data.end_date:
        if data.end_date < data.start_date:
            raise HTTPException(422, "도착일이 출발일보다 빠릅니다")

        days = (data.end_date - data.start_date).days + 1
        season = get_season(data.start_date.month)

    elif data.start_date or data.end_date:
        raise HTTPException(422, "출발일과 도착일을 모두 입력해야 합니다")

    else:
        if data.days is None or data.season is None:
            raise HTTPException(422, "여행 일수와 계절이 필요합니다")

        days = data.days
        season = data.season

    cur = conn.execute(
        """
        INSERT INTO trips (
            name, course, days, people, season,
            water_sources, start_date, end_date
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            data.name,
            data.course,
            days,
            data.people,
            season,
            data.water_sources,
            data.start_date.isoformat() if data.start_date else None,
            data.end_date.isoformat() if data.end_date else None,
        ),
    )

    conn.commit()

    return {
        **data.model_dump(),
        "id": cur.lastrowid,
        "days": days,
        "season": season,
    }


@router.get("", response_model=list[Trip])
def list_trips(conn: sqlite3.Connection = Depends(get_connection)):
    rows = conn.execute("SELECT * FROM trips ORDER BY id DESC").fetchall()
    return [dict(r) for r in rows]


@router.get("/{trip_id}", response_model=Trip)
def get_trip(trip_id: int, conn: sqlite3.Connection = Depends(get_connection)):
    row = conn.execute("SELECT * FROM trips WHERE id = ?", (trip_id,)).fetchone()
    if row is None:
        raise HTTPException(404, "여행을 찾을 수 없습니다")
    return dict(row)


@router.patch("/{trip_id}", response_model=Trip)
def update_trip(
    trip_id: int,
    data: TripUpdate,
    conn: sqlite3.Connection = Depends(get_connection)
):
    row = conn.execute(
        "SELECT * FROM trips WHERE id = ?", (trip_id,)
    ).fetchone()

    if row is None:
        raise HTTPException(404, "여행을 찾을 수 없습니다")

    m = {**dict(row), **data.model_dump(exclude_none=True)}

    start = m.get("start_date")
    end = m.get("end_date")

    if start and end:
        start = start if isinstance(start, date) else date.fromisoformat(start)
        end = end if isinstance(end, date) else date.fromisoformat(end)

        if end < start:
            raise HTTPException(422, "도착일이 출발일보다 빠릅니다")

        m["start_date"] = start.isoformat()
        m["end_date"] = end.isoformat()
        m["days"] = (end - start).days + 1
        m["season"] = get_season(start.month)

    elif start or end:
        raise HTTPException(422, "출발일과 도착일을 모두 입력해야 합니다")

    conn.execute(
        """
        UPDATE trips
        SET name=?, course=?, days=?, people=?, season=?,
            water_sources=?, start_date=?, end_date=?
        WHERE id=?
        """,
        (
            m["name"],
            m["course"],
            m["days"],
            m["people"],
            m["season"],
            m["water_sources"],
            m.get("start_date"),
            m.get("end_date"),
            trip_id,
        ),
    )

    conn.commit()
    return m


@router.delete("/{trip_id}", status_code=204)
def delete_trip(trip_id: int, conn: sqlite3.Connection = Depends(get_connection)):
    cur = conn.execute("DELETE FROM trips WHERE id = ?", (trip_id,))
    conn.commit()
    if cur.rowcount == 0:
        raise HTTPException(404, "여행을 찾을 수 없습니다")
    
@router.get("/{trip_id}/food", response_model=FoodPlan)
def trip_food(
    trip_id: int,
    emergency_days: int = Query(1, ge=0, le=3),
    conn: sqlite3.Connection = Depends(get_connection),
):
    row = conn.execute("SELECT * FROM trips WHERE id = ?", (trip_id,)).fetchone()
    if row is None:
        raise HTTPException(404, "여행을 찾을 수 없습니다")
    return food_plan(row["days"], row["people"], row["season"], emergency_days)

@router.get("/{trip_id}/water", response_model=WaterPlan)
def trip_water(trip_id: int, conn: sqlite3.Connection = Depends(get_connection)):
    row = conn.execute("SELECT * FROM trips WHERE id = ?", (trip_id,)).fetchone()
    if row is None:
        raise HTTPException(404, "여행을 찾을 수 없습니다")
    has_source = bool(row["water_sources"].strip())
    return water_plan(row["days"], row["people"], row["season"], has_source)


@router.get("/{trip_id}/pack-summary", response_model=PackSummary)
def trip_pack_summary(
    trip_id: int,
    emergency_days: int = Query(1, ge=0, le=3),
    conn: sqlite3.Connection = Depends(get_connection),
):
    row = conn.execute("SELECT * FROM trips WHERE id = ?", (trip_id,)).fetchone()
    if row is None:
        raise HTTPException(404, "여행을 찾을 수 없습니다")

    gear_rows = [dict(r) for r in conn.execute("SELECT * FROM gear").fetchall()]
    gear_g = total_weight(gear_rows)

    saved_meal = conn.execute(
        "SELECT food_g_per_person_total FROM trip_meal_plans WHERE trip_id = ?",
        (trip_id,),
    ).fetchone()

    if saved_meal:
        food_g = saved_meal["food_g_per_person_total"]
    else:
        food = food_plan(
            row["days"], row["people"], row["season"], emergency_days
        )
        food_g = food["per_person_per_day_g"] * food["planned_days"]
    has_source = bool(row["water_sources"].strip())
    water = water_plan(row["days"], row["people"], row["season"], has_source)
    water_g = round(water["carry_l_per_person"] * 1000)  # 1인분

    return pack_summary(gear_g, food_g, water_g)