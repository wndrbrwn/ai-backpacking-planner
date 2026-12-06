import httpx

from app.config import OPENROUTER_API_KEY, OPENROUTER_MODELS, OPENROUTER_URL


class LLMError(Exception):
    pass


def chat(messages: list[dict], temperature: float = 0.3) -> str:
    if not OPENROUTER_API_KEY:
        raise LLMError("OPENROUTER_API_KEY가 설정되지 않았습니다 (.env 확인)")

    errors = []
    for model in OPENROUTER_MODELS:
        try:
            resp = httpx.post(
                OPENROUTER_URL,
                headers={"Authorization": f"Bearer {OPENROUTER_API_KEY}"},
                json={"model": model, "messages": messages, "temperature": temperature},
                timeout=60,
            )
            resp.raise_for_status()
            return resp.json()["choices"][0]["message"]["content"]
        except (httpx.HTTPError, KeyError, IndexError) as e:
            errors.append(f"{model}: {e}")

    raise LLMError("모든 모델 호출 실패 → " + " | ".join(errors))