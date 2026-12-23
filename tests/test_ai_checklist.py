import pytest

from app.services import ai_checklist
from app.services.ai_checklist import build_messages, extract_json, generate_checklist


def test_extract_plain_json():
    assert extract_json('{"a": 1}') == {"a": 1}


def test_extract_fenced_json():
    text = '설명입니다\n```json\n{"a": 1}\n```\n끝'
    assert extract_json(text) == {"a": 1}


def test_extract_json_with_surrounding_text():
    assert extract_json('결과: {"a": 1} 입니다') == {"a": 1}


def test_extract_no_json_raises():
    with pytest.raises(ValueError):
        extract_json("JSON이 없는 응답")


def test_build_messages_contains_gear():
    ctx = {"trip": {"name": "테스트"}, "gear": [{"name": "텐트"}], "pack": {}}
    msgs = build_messages(ctx)
    assert msgs[0]["role"] == "system"
    assert "텐트" in msgs[1]["content"]


def test_empty_list_is_retried_with_feedback(monkeypatch):
    replies = iter([
        '{"summary": "", "missing_items": []}',
        '{"summary": "", "missing_items": [{"name": "헤드램프", "category": "조명",'
        ' "reason": "야간", "priority": "essential"}]}',
    ])
    sent = []

    def fake_chat(messages):
        sent.append(messages)
        return next(replies)

    monkeypatch.setattr(ai_checklist, "chat", fake_chat)
    result = generate_checklist({})
    assert [i.name for i in result.missing_items] == ["헤드램프"]
    assert "비어 있습니다" in sent[1][-1]["content"]
