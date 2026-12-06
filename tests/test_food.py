from app.services.food import food_plan


def test_summer_one_person_two_days():
    p = food_plan(days=2, people=1, season="summer", emergency_days=1)
    assert p["planned_days"] == 3
    assert p["total_kcal"] == 2300 * 3
    assert p["total_weight_g"] == round(2300 * 3 / 4.5)


def test_people_scale():
    one = food_plan(2, 1, "winter")["total_kcal"]
    two = food_plan(2, 2, "winter")["total_kcal"]
    assert two == one * 2


def test_meal_ratio_sums_to_daily():
    p = food_plan(1, 1, "spring", emergency_days=0)
    total = sum(m["kcal"] for m in p["meals_per_day"].values())
    assert abs(total - 2500) <= 2