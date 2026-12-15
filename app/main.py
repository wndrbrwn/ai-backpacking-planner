from contextlib import asynccontextmanager, contextmanager
from pathlib import Path
from fastapi import FastAPI
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from app.database import init_db, get_connection
from app.routers import ai, gear, trips, checklist, meal
from app.services import checklist_store

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()

    with contextmanager(get_connection)() as _conn:
        checklist_store.init_table(_conn)

    yield

app = FastAPI(title="AI Backpacking Planner", lifespan=lifespan)

app.include_router(gear.router)
app.include_router(trips.router)
app.include_router(ai.router)
app.include_router(checklist.router)
app.include_router(meal.router)

STATIC_DIR = Path(__file__).parent / "static"

@app.get("/", include_in_schema=False)
def root():
    return RedirectResponse("/app/")

app.mount("/app", StaticFiles(directory=STATIC_DIR, html=True), name="static")