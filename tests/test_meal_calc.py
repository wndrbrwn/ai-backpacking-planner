import pytest

from app.routers.meal import calc_food_plan, parse_menu


def test_calc_food_plan_basic():
    p = calc_food_plan(days=3, people=2, daily_kcal=2800)
    assert p["food_g_per_person_per_day"] == 700
    assert p["food_g_per_person_total"] == 2100
    assert p["food_g_all"] == 4200
    assert p["total_kcal"] == 2800 * 3 * 2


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