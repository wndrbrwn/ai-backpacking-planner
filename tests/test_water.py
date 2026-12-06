from app.services.water import water_plan

def test_with_source_carries_less():
    p = water_plan(days=2, people=1, season="summer", has_source=True)
    assert p["carry_l_per_person"] == 1.8  # 3.5 * 0.5 = 1.75 → 1.8
    assert p["purification_needed"] is True


def test_no_source_carries_all():
    p = water_plan(days=2, people=1, season="summer", has_source=False)
    assert p["carry_l_per_person"] == 7.0
    assert p["carry_weight_g"] == 7000
    assert any("수원이 없어" in w for w in p["warnings"])


def test_people_scale():
    one = water_plan(2, 1, "winter", False)["carry_l_total"]
    two = water_plan(2, 2, "winter", False)["carry_l_total"]
    assert one == 5.0
    assert two == 10.0