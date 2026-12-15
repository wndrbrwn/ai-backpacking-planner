import sqlite3

CREATE_SQL = """
CREATE TABLE IF NOT EXISTS checklist_items (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    trip_id   INTEGER NOT NULL,
    category  TEXT NOT NULL DEFAULT '기타',
    name      TEXT NOT NULL,
    reason    TEXT,
    checked   INTEGER NOT NULL DEFAULT 0,
    FOREIGN KEY (trip_id) REFERENCES trips(id) ON DELETE CASCADE
)
"""


def init_table(conn: sqlite3.Connection) -> None:
    conn.execute(CREATE_SQL)
    conn.commit()


def _row_to_dict(row: sqlite3.Row) -> dict:
    d = dict(row)
    d["checked"] = bool(d["checked"])  # 0/1 -> False/True
    return d


def replace_items(conn: sqlite3.Connection, trip_id: int, items: list[dict]) -> list[dict]:
    """해당 trip의 기존 항목을 모두 지우고 새 항목으로 교체한다."""
    conn.row_factory = sqlite3.Row
    conn.execute("DELETE FROM checklist_items WHERE trip_id = ?", (trip_id,))
    for item in items:
        name = (item.get("name") or "").strip()
        if not name:
            continue  # 이름 없는 항목은 건너뜀
        conn.execute(
            "INSERT INTO checklist_items (trip_id, category, name, reason) VALUES (?, ?, ?, ?)",
            (trip_id, item.get("category") or "기타", name, item.get("reason")),
        )
    conn.commit()
    return list_items(conn, trip_id)


def list_items(conn: sqlite3.Connection, trip_id: int) -> list[dict]:
    conn.row_factory = sqlite3.Row
    rows = conn.execute(
        "SELECT * FROM checklist_items WHERE trip_id = ? ORDER BY category, id",
        (trip_id,),
    ).fetchall()
    return [_row_to_dict(r) for r in rows]


def set_checked(conn: sqlite3.Connection, item_id: int, checked: bool) -> dict | None:
    """항목 체크/해제. 항목이 없으면 None."""
    conn.row_factory = sqlite3.Row
    cur = conn.execute(
        "UPDATE checklist_items SET checked = ? WHERE id = ?",
        (1 if checked else 0, item_id),
    )
    conn.commit()
    if cur.rowcount == 0:
        return None
    row = conn.execute("SELECT * FROM checklist_items WHERE id = ?", (item_id,)).fetchone()
    return _row_to_dict(row)


def progress(conn: sqlite3.Connection, trip_id: int) -> dict:
    items = list_items(conn, trip_id)
    total = len(items)
    done = sum(1 for i in items if i["checked"])
    return {
        "total": total,
        "checked": done,
        "remaining": total - done,
        "percent": round(done / total * 100, 1) if total else 0.0,
    }