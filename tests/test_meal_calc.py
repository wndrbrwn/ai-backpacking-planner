import pytest

from app.routers import meal
from app.routers.meal import calc_food_plan, generate_menu, parse_menu
from app.services.food import food_plan
from app.services.llm import LLMError


def test_calc_food_plan_basic():
    p = calc_food_plan(days=3, people=2, daily_kcal=2800)
    assert p["planned_days"] == 4  # 3일 + 예비 1일
    assert p["food_g_per_person_per_day"] == 622  # 2800 / 4.5
    assert p["food_g_per_person_total"] == 622 * 4
    assert p["food_g_all"] == 622 * 4 * 2
    assert p["total_kcal"] == 2800 * 4 * 2


def test_same_basis_as_default_food_plan():
    default = food_plan(days=3, people=2, season="winter")
    p = calc_food_plan(days=3, people=2, daily_kcal=3000)
    assert p["total_kcal"] == default["total_kcal"]
    assert p["food_g_per_person_per_day"] == default["per_person_per_day_g"]
    assert p["planned_days"] == default["planned_days"]


def test_parse_menu_strips_noise():
    text = '설명입니다\n```json\n{"days":[{"day":1}]}\n```'
    data = parse_menu(text)
    assert data["days"][0]["day"] == 1
    assert data["shopping_list"] == [] and data["tips"] == []


def test_parse_menu_rejects_bad():
    with pytest.raises(ValueError):
        parse_menu("그냥 텍스트")
    with pytest.raises(ValueError):
        parse_menu('{"days": []}')

def test_generate_menu_retries_bad_response(monkeypatch):
    replies = iter(["그냥 텍스트", '{"days":[{"day":1}]}'])
    monkeypatch.setattr(meal, "chat", lambda *a, **k: next(replies))
    assert generate_menu("prompt")["days"] == [{"day": 1}]


def test_generate_menu_gives_up(monkeypatch):
    monkeypatch.setattr(meal, "chat", lambda *a, **k: "그냥 텍스트")
    with pytest.raises(LLMError):
        generate_menu("prompt")
