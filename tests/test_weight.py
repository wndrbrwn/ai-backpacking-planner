from app.services.weight import total_weight, weight_by_category

ITEMS = [
    {"category": "텐트", "weight_g": 1200, "quantity": 1},
    {"category": "조리", "weight_g": 250, "quantity": 2},
    {"category": "조리", "weight_g": 100, "quantity": 1},
]


def test_total_weight():
    assert total_weight(ITEMS) == 1800


def test_weight_by_category():
    assert weight_by_category(ITEMS) == {"텐트": 1200, "조리": 600}


def test_empty():
    assert total_weight([]) == 0
    assert weight_by_category([]) == {}