import json
import re

from pydantic import ValidationError

from app.schemas import AIChecklist
from app.services.llm import LLMError, chat

SYSTEM_PROMPT = """너는 백패킹 준비 전문가다.
사용자가 준 여행 정보, 보유 장비 목록, 무게 요약을 보고 '빠진 준비물'을 추천한다.

규칙:
- 무게는 이미 계산되어 있다. 직접 다시 계산하지 마라.
- 보유 장비 목록에 이미 있는 물건은 추천하지 마라.
- 계절, 일수, 인원, 수원 유무, 총 배낭 무게를 고려하라.
- priority는 essential(필수), recommended(권장), optional(선택) 중 하나만 쓴다.
- 반드시 아래 JSON 형식으로만 답하라. 설명, 마크다운, 코드블록 없이 JSON만 출력한다.

{
  "summary": "전체 준비 상태 한두 문장 요약",
  "missing_items": [
    {"name": "물건 이름", "category": "분류", "reason": "필요한 이유", "priority": "essential"}
  ],
  "tips": ["짧은 조언"]
}
"""


def build_messages(ctx: dict) -> list[dict]:
    user_content = "다음 데이터를 보고 빠진 준비물을 추천해줘.\n\n" + json.dumps(
        ctx, ensure_ascii=False, indent=2
    )
    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_content},
    ]


def extract_json(text: str) -> dict:
    text = text.strip()
    fence = re.search(r"```(?:json)?\s*(.*?)```", text, re.DOTALL)
    if fence:
        text = fence.group(1).strip()
    start, end = text.find("{"), text.rfind("}")
    if start == -1 or end == -1:
        raise ValueError("응답에서 JSON을 찾지 못했습니다")
    return json.loads(text[start : end + 1])


class EmptyChecklistError(ValueError):
    """형식은 맞지만 저장할 추천 항목이 하나도 없는 응답."""


def parse_checklist(text: str) -> AIChecklist:
    result = AIChecklist(**extract_json(text))
    # 이름이 빈 항목은 저장되지 않으므로 빈 목록과 똑같이 취급한다
    result.missing_items = [i for i in result.missing_items if i.name.strip()]
    if not result.missing_items:
        raise EmptyChecklistError("추천 항목이 비어 있습니다")
    return result


def generate_checklist(ctx: dict, retries: int = 2) -> AIChecklist:
    messages = build_messages(ctx)
    last_error = ""
    for _ in range(retries + 1):
        raw = chat(messages)
        try:
            return parse_checklist(raw)
        except EmptyChecklistError as e:
            last_error = str(e)
            feedback = "추천 항목이 비어 있습니다. missing_items에 준비물을 1개 이상 넣어 지정한 JSON만 다시 출력하세요."
        except (ValueError, ValidationError) as e:
            last_error = str(e)
            feedback = "JSON 형식이 올바르지 않습니다. 설명 없이 지정한 JSON만 다시 출력하세요."
        messages = messages + [
            {"role": "assistant", "content": raw},
            {"role": "user", "content": feedback},
        ]
    raise LLMError(f"AI 응답을 사용할 수 없습니다: {last_error}")