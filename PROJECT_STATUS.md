# PROJECT_STATUS

## 현재까지 완료
- 프로젝트 초기화 (venv, Git, GitHub)
- MVP 1: 장비 CRUD + 총 무게/카테고리별 무게 계산

## 수정/생성한 파일
- app/main.py, app/database.py, app/schemas.py
- app/routers/gear.py, app/services/weight.py
- tests/test_weight.py

## 프로젝트 구조
- app/ (main, database, schemas, routers/, services/)
- tests/
- README.md, PROJECT_STATUS.md, requirements.txt

## 기술 스택 / 설계 결정
- Python, FastAPI, SQLite(sqlite3), Pydantic, pytest
- 무게 계산은 services/weight.py의 순수 Python 함수
- API: POST/GET/PATCH/DELETE /gear, POST /gear/bulk, POST /gear/bulk-delete,
  DELETE /gear (전체 삭제), GET /gear/summary
- 주의: /summary 등 고정 경로는 /{gear_id}보다 먼저 정의
- DB 파일(backpacking.db)은 .gitignore 처리

## 테스트 결과
- pytest: weight 함수 테스트 통과
- /docs에서 장비 등록 후 /gear/summary 총 무게 정상 확인

## 미해결 오류
- 없음

## 다음 작업
- MVP 2: trips 테이블/API (여행 일수, 인원, 계절, 코스)
- 식량(칼로리/무게)·물 보급 계산 서비스
