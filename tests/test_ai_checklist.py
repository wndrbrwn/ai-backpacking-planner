import pytest

from app.services.ai_checklist import build_messages, extract_json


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