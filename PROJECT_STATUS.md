# PROJECT_STATUS

## 프로젝트 개요
AI Backpacking Planner: 장비 무게, 식량/물 계획, AI 준비물 추천 도우미 (GitHub 포트폴리오용)
원칙: MVP 우선, 계산은 순수 Python, AI는 추천/문장 생성만. 기존 ai-chat-backend와 별도 프로젝트.

## 현재까지 완료
- MVP 1: 장비 CRUD, 총 무게/카테고리별 무게 계산, 일괄 등록/삭제
- MVP 2: trips CRUD, 식량 계산, 물 계산, 총 배낭 무게(pack-summary)
- MVP 3 (일부): OpenRouter 연동(무료 모델, 다중 모델 폴백), AI 빠진 준비물 추천(JSON 파싱/재시도)

## API 목록
- /gear: POST, GET, PATCH/{id}, DELETE/{id}, DELETE(전체), POST /bulk, POST /bulk-delete, GET /summary
- /trips: POST, GET, GET/{id}, PATCH/{id}, DELETE/{id}
- /trips/{id}/food, /trips/{id}/water, /trips/{id}/pack-summary
- /ai/ping, POST /ai/trips/{id}/checklist

## 프로젝트 구조
- app/main.py, config.py, database.py, schemas.py
- app/routers/: gear.py, trips.py, ai.py
- app/services/: weight.py, food.py, water.py, pack.py, llm.py, trip_context.py, ai_checklist.py
- tests/: test_weight, test_food, test_water, test_pack, test_ai_checklist
- .env(커밋 금지), .env.example, pytest.ini, requirements.txt

## 기술 스택 / 설계 결정
- Python 3.12, FastAPI, SQLite(sqlite3), Pydantic, pytest, httpx, python-dotenv
- 식량/물은 1인 기준으로 pack-summary 합산 (등록 장비 = 내 배낭 기준)
- 식량: 계절별 kcal, 4.5kcal/g, 비상식량 1일 / 물: 계절별 L, 수원 유무로 휴대량 분기
- LLM: .env의 OPENROUTER_MODELS(쉼표 구분)를 순서대로 시도, JSON 파싱 실패 시 재시도
- 라우트 순서 주의: 고정 경로(/summary 등)를 /{id}보다 먼저 정의

## 테스트 결과
- pytest 전체 통과, /docs에서 각 API 수동 확인 완료
- POST /ai/trips/1/checklist 정상 응답 확인

## 미해결 오류
- 없음

## 알려진 한계
- 수원은 문자열 하나로만 입력 (구간별 수원 미지원)
- 무료 모델은 429/형식 오류 가능성 있음
- 영양/식단은 칼로리·무게 비율만 계산 (구체 메뉴 추천 없음)

## 다음 작업
1. AI 체크리스트를 DB에 저장하고 항목별 체크 표시(체크 API)
2. AI 식단 추천(구체 메뉴, 칼로리/무게 기준)
3. 간단한 웹 화면, README 정리
4. 이후: 백패킹 가이드 문서 기반 RAG(Chroma)
