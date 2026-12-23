import json

import pytest
from fastapi.testclient import TestClient

from app import database
from app.main import app
from app.routers import meal
from app.services import ai_checklist

ITEM = {"name": "헤드램프", "category": "조명", "reason": "야간", "priority": "essential"}


def reply(items):
    return json.dumps({"summary": "", "missing_items": items}, ensure_ascii=False)


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(database, "DB_PATH", str(tmp_path / "new.db"))
    with TestClient(app) as c:
        yield c


@pytest.fixture
def trip_id(client):
    res = client.post(
        "/trips",
        json={"name": "설악산", "days": 2, "season": "winter", "water_sources": "계곡"},
    )
    assert res.status_code == 201
    return res.json()["id"]


def test_trip_saved_on_fresh_db(client, trip_id):
    assert client.get(f"/trips/{trip_id}").json()["water_sources"] == "계곡"


@pytest.mark.parametrize("bad", [[], [{**ITEM, "name": " "}]])
def test_empty_recommendation_keeps_checklist(client, trip_id, monkeypatch, bad):
    url = f"/ai/trips/{trip_id}/checklist"
    monkeypatch.setattr(ai_checklist, "chat", lambda *a, **k: reply([ITEM]))
    created = client.post(url)
    assert created.status_code == 200
    assert [i["name"] for i in created.json()["items"]] == ["헤드램프"]

    monkeypatch.setattr(ai_checklist, "chat", lambda *a, **k: reply(bad))
    assert client.post(url).status_code == 502
    items = client.get(f"/trips/{trip_id}/checklist").json()["items"]
    assert [i["name"] for i in items] == ["헤드램프"]


def test_meal_plan_with_same_kcal_keeps_pack_weight(client, trip_id, monkeypatch):
    before = client.get(f"/trips/{trip_id}/pack-summary").json()
    monkeypatch.setattr(meal, "chat", lambda *a, **k: '{"days":[{"day":1}]}')
    res = client.post("/ai/meal-plan", json={"days": 1, "trip_id": trip_id, "daily_kcal": 3000})
    assert res.status_code == 200
    assert client.get(f"/ai/meal-plan/{trip_id}").status_code == 200
    assert client.get(f"/trips/{trip_id}/pack-summary").json() == before
