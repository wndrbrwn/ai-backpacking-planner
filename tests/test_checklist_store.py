import sqlite3
import pytest

from app.services import checklist_store as store


@pytest.fixture
def conn():
    c = sqlite3.connect(":memory:")
    c.execute("PRAGMA foreign_keys = ON")  # 외래키 켜기 (연결마다 필요)
    c.execute("CREATE TABLE trips (id INTEGER PRIMARY KEY, name TEXT)")
    c.execute("INSERT INTO trips (id, name) VALUES (1, '테스트 여행')")
    c.commit()
    store.init_table(c)
    return c


ITEMS = [
    {"category": "안전", "name": "구급약", "reason": "응급 대비"},
    {"category": "취사", "name": "라이터"},
    {"name": "  "},  # 이름 없음 -> 무시되어야 함
]


def test_replace_and_list(conn):
    saved = store.replace_items(conn, 1, ITEMS)
    assert len(saved) == 2
    assert all(i["checked"] is False for i in saved)


def test_replace_overwrites_old_items(conn):
    store.replace_items(conn, 1, ITEMS)
    store.replace_items(conn, 1, [{"name": "헤드랜턴"}])
    items = store.list_items(conn, 1)
    assert [i["name"] for i in items] == ["헤드랜턴"]
    assert items[0]["category"] == "기타"  # 기본값


def test_set_checked_and_progress(conn):
    saved = store.replace_items(conn, 1, ITEMS)
    updated = store.set_checked(conn, saved[0]["id"], True)
    assert updated["checked"] is True
    p = store.progress(conn, 1)
    assert p == {"total": 2, "checked": 1, "remaining": 1, "percent": 50.0}

    store.set_checked(conn, saved[0]["id"], False)
    assert store.progress(conn, 1)["checked"] == 0


def test_set_checked_not_found(conn):
    assert store.set_checked(conn, 999, True) is None


def test_progress_empty(conn):
    assert store.progress(conn, 1)["percent"] == 0.0


def test_cascade_delete(conn):
    store.replace_items(conn, 1, ITEMS)
    conn.execute("DELETE FROM trips WHERE id = 1")
    conn.commit()
    assert store.list_items(conn, 1) == []