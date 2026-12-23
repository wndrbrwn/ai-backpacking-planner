# AI Backpacking Planner

백패킹 준비를 한 곳에서: 일정·장비·무게·식량·물·체크리스트, 그리고 AI 추천.

A practical backpacking prep tool with a retro pixel-art identity. Weight and food math is plain Python; the LLM only writes recommendations.

![Dashboard](docs/screenshots/dashboard.png)

## Features

| Screen    | What it does                                                                |
| --------- | --------------------------------------------------------------------------- |
| Dashboard | D-day, trip summary, quest progress, total pack weight                      |
| Inventory | RPG-style gear slots, category filter, edit/delete, weight by category      |
| Trips     | Course timeline, food/water calculation, pack summary                       |
| Quest     | AI-generated checklist grouped by category, persistent check state, XP bar  |
| Meal      | AI meal plan with calorie and food-weight targets, saved per trip in SQLite |

![Inventory](docs/screenshots/inventory.png)
![Quest](docs/screenshots/quest.png)
![Meal](docs/screenshots/meal.png)

## Design decisions

- **Deterministic core, AI at the edges.** Weights, calories, and water are calculated in Python with unit tests. The LLM is used for checklist items and menu text only.
- **LLM output is validated.** Responses are parsed defensively with JSON extraction and required-field validation. Invalid AI responses return clear API errors instead of breaking the UI.
- **No frontend build step.** Vanilla HTML/CSS/JS served by FastAPI. Pixel font is used only for headings and labels; body text stays readable.
- **SQLite with foreign keys enabled per connection** (`PRAGMA foreign_keys = ON`), so deleting a trip cascades to its checklist and saved meal plan.

## Tech stack

Python · FastAPI · SQLite · Pydantic · httpx · OpenRouter (LLM) · pytest · Vanilla JS

## Getting started

```bash
git clone https://github.com/wndrbrwn/ai-backpacking-planner.git
cd ai-backpacking-planner
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

Create a `.env` file in the project root:

```env
OPENROUTER_API_KEY=your_api_key
OPENROUTER_MODELS=your_model_id
```

Run the application:

```bash
uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000/app/ (API docs: http://127.0.0.1:8000/docs)

## Tests

```bash
pytest -v
```

## API overview

| Method       | Path                       | Description                                                   |
| ------------ | -------------------------- | ------------------------------------------------------------- |
| GET/POST     | `/gear`                    | List / create gear                                            |
| PATCH/DELETE | `/gear/{id}`               | Update / delete gear                                          |
| GET          | `/gear/summary`            | Total weight summary                                          |
| GET/POST     | `/trips`                   | List / create trips                                           |
| PATCH/DELETE | `/trips/{id}`              | Update / delete a trip                                        |
| GET          | `/trips/{id}/pack-summary` | Food, water, and pack weight                                  |
| POST         | `/ai/trips/{id}/checklist` | Generate and save AI checklist                                |
| GET          | `/trips/{id}/checklist`    | Read checklist                                                |
| PATCH        | `/checklist/items/{id}`    | Toggle an item                                                |
| POST         | `/ai/meal-plan`            | Generate an AI meal plan; saves it when `trip_id` is provided |
| GET          | `/ai/meal-plan/{trip_id}`  | Retrieve a saved meal plan                                    |

Saved meal plans are linked to trips using `trip_id`. Their food weight is reflected in the corresponding trip's Pack Summary.

## Roadmap

- [ ] Backpacking guide Q&A with RAG (Chroma)
- [ ] Route map (Leaflet)
- [ ] Multiple water sources per trip
- [ ] Deployment (SQLite needs persistent storage)

## Known limitations

- Free OpenRouter models may return 429 or malformed output; the app reports it and you can retry.
- Water source is a single text field.
- Meal plans are saved in SQLite only when a trip is selected; standalone meal generation is not persisted.
