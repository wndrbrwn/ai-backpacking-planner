import json
import os
import sqlite3
import httpx
from fastapi import APIRouter, HTTPException, Depends
from app.database import get_connection
from pydantic import BaseModel, Field

router = APIRouter(prefix="/ai", tags=["ai-meal"])

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
API_KEY_ENV = "OPENROUTER_API_KEY"
MODEL_ENV = "OPENROUTER_MODELS"

KCAL_PER_G = 4.0  # 동결건조/에너지바 등 백패킹 식량 평균 열량 밀도 가정


class MealRequest(BaseModel):
    days: int = Field(ge=1, le=14)
    people: int = Field(1, ge=1, le=6)
    daily_kcal: int = Field(2800, ge=1500, le=4500)
    style: str = Field("가벼운 조리", max_length=100)
    avoid: str = Field("", max_length=200)
    use_stove: bool = True
    trip_id: int | None = Field(default=None, ge=1)


def calc_food_plan(days: int, people: int, daily_kcal: int) -> dict:
    """순수 Python 계산: 총 열량과 식량 무게 목표."""
    per_person_day_g = round(daily_kcal / KCAL_PER_G)
    per_person_total_g = per_person_day_g * days
    return {
        "days": days,
        "people": people,
        "daily_kcal": daily_kcal,
        "total_kcal": daily_kcal * days * people,
        "food_g_per_person_per_day": per_person_day_g,
        "food_g_per_person_total": per_person_total_g,
        "food_g_all": per_person_total_g * people,
    }


def build_prompt(req: MealRequest, plan: dict) -> str:
    stove = "버너 사용 가능" if req.use_stove else "버너 없음(조리 없이 먹는 음식만)"
    return f"""너는 백패킹 식단 전문가다. 아래 조건으로 {req.days}일치 식단을 만들어라.
- 인원: {req.people}명
- 1인 1일 목표 열량: {req.daily_kcal}kcal
- 1인 1일 식량 무게 목표: 약 {plan['food_g_per_person_per_day']}g (가볍고 열량 밀도 높게)
- 스타일: {req.style}
- 못 먹는 음식/피할 것: {req.avoid or '없음'}
- 조리: {stove}

반드시 아래 JSON만 출력해라. 설명, 코드펜스 금지.
{{
  "days": [
    {{"day": 1, "breakfast": "", "lunch": "", "dinner": "", "snacks": "", "approx_kcal": 0}}
  ],
  "shopping_list": [{{"name": "", "amount": ""}}],
  "tips": [""]
}}"""


def parse_menu(text: str) -> dict:
    start, end = text.find("{"), text.rfind("}")
    if start == -1 or end <= start:
        raise ValueError("JSON not found")
    data = json.loads(text[start : end + 1])
    if not isinstance(data.get("days"), list) or not data["days"]:
        raise ValueError("days missing")
    data.setdefault("shopping_list", [])
    data.setdefault("tips", [])
    return data


@router.post("/meal-plan")
def create_meal_plan(
    req: MealRequest,
    conn: sqlite3.Connection = Depends(get_connection),
):
    # 여행을 선택했다면 실제 여행 정보를 기준으로 일수와 인원을 결정
    if req.trip_id is not None:
        trip = conn.execute(
            "SELECT * FROM trips WHERE id = ?", (req.trip_id,)
        ).fetchone()

        if trip is None:
            raise HTTPException(404, "여행을 찾을 수 없습니다.")

        if trip["days"] > 14:
            raise HTTPException(422, "Meal 식단 생성은 최대 14일까지 지원합니다.")

        if trip["people"] > 6:
            raise HTTPException(422, "Meal 식단 생성은 최대 6명까지 지원합니다.")

        req = req.model_copy(
            update={
                "days": trip["days"],
                "people": trip["people"],
            }
        )

    key = os.getenv(API_KEY_ENV)
    model = os.getenv(MODEL_ENV, "").split(",")[0].strip()

    if not key or not model:
        raise HTTPException(500, "OpenRouter 환경변수가 설정되지 않았습니다.")

    plan = calc_food_plan(req.days, req.people, req.daily_kcal)

    try:
        res = httpx.post(
            OPENROUTER_URL,
            headers={"Authorization": f"Bearer {key}"},
            json={
                "model": model,
                "messages": [
                    {"role": "user", "content": build_prompt(req, plan)}
                ],
                "temperature": 0.6,
            },
            timeout=60,
        )
    except httpx.HTTPError:
        raise HTTPException(503, "AI 서버에 연결하지 못했습니다.")

    if res.status_code == 429:
        raise HTTPException(503, "AI 요청이 몰렸습니다. 잠시 후 다시 시도하세요.")

    if res.status_code != 200:
        raise HTTPException(502, f"AI 응답 오류({res.status_code})")

    try:
        content = res.json()["choices"][0]["message"]["content"]
        if not isinstance(content, str):
            raise ValueError("AI 응답이 비어 있습니다.")
        menu = parse_menu(content)
    except (KeyError, IndexError, TypeError, ValueError, json.JSONDecodeError):
        raise HTTPException(502, "AI 응답 형식이 올바르지 않습니다. 다시 시도하세요.")

    # 선택한 여행이 있을 때만 DB에 저장
    if req.trip_id is not None:
        conn.execute(
            """
            INSERT INTO trip_meal_plans (
                trip_id,
                plan_json,
                menu_json,
                food_g_per_person_total,
                food_g_all
            )
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(trip_id) DO UPDATE SET
                plan_json = excluded.plan_json,
                menu_json = excluded.menu_json,
                food_g_per_person_total = excluded.food_g_per_person_total,
                food_g_all = excluded.food_g_all,
                updated_at = CURRENT_TIMESTAMP
            """,
            (
                req.trip_id,
                json.dumps(plan, ensure_ascii=False),
                json.dumps(menu, ensure_ascii=False),
                plan["food_g_per_person_total"],
                plan["food_g_all"],
            ),
        )
        conn.commit()

    return {"plan": plan, "menu": menu}


@router.get("/meal-plan/{trip_id}")
def get_saved_meal_plan(
    trip_id: int,
    conn: sqlite3.Connection = Depends(get_connection),
):
    row = conn.execute(
        "SELECT plan_json, menu_json FROM trip_meal_plans WHERE trip_id = ?",
        (trip_id,),
    ).fetchone()

    if row is None:
        raise HTTPException(404, "저장된 식단이 없습니다.")

    return {
        "trip_id": trip_id,
        "plan": json.loads(row["plan_json"]),
        "menu": json.loads(row["menu_json"]),
    }