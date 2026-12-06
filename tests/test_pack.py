from app.services.pack import pack_summary


def test_total():
    p = pack_summary(gear_g=8000, food_g=1500, water_g=1800)
    assert p["total_g"] == 11300
    assert p["base_weight_g"] == 8000
    assert p["consumable_g"] == 3300
    assert p["warnings"] == []


def test_warning_15kg():
    p = pack_summary(10000, 3000, 3000)
    assert len(p["warnings"]) == 1


def test_warning_20kg():
    p = pack_summary(14000, 3000, 4000)
    assert "20kg" in p["warnings"][0]