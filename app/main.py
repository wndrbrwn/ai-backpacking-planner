from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.database import init_db
from app.routers import ai, gear, trips


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title="AI Backpacking Planner", lifespan=lifespan)
app.include_router(gear.router)
app.include_router(trips.router)
app.include_router(ai.router)

@app.get("/")
def root():
    return {"status": "ok"}