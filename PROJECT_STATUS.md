# PROJECT_STATUS

## 현재까지 완료
- 프로젝트 폴더, 가상환경(.venv), Git 저장소 초기화

## 기술 스택
- Python, FastAPI, SQLite(sqlite3), Pydantic, pytest
- OpenRouter (MVP 3에서 연동)

## 설계 결정
- MVP 1: 장비 CRUD + 총 무게 계산 (AI 없음)
- MVP 2: 여행 정보 + 식량/물 계산 (규칙 기반)
- MVP 3: AI 준비물 추천/체크리스트
- 무게 등 계산은 순수 Python, AI는 추천/문장 생성만

## 프로젝트 구조
- README.md, PROJECT_STATUS.md, .gitignore

## 미해결 오류
- 없음

## 다음 작업
- FastAPI 설치 및 app/main.py 생성
- 장비(gear) 테이블과 CRUD API 구현
