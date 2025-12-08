from fastapi import FastAPI
from core.config import get_settings
from db.db_connection import init_db
from contextlib import asynccontextmanager
from routes.documents import router as DocumentRouter

settings = get_settings()

@asynccontextmanager
async def lifespan(app:FastAPI):
    init_db()
    yield

app = FastAPI(title=settings.app_name, lifespan=lifespan, version="0.1.0")

app.include_router(DocumentRouter, prefix="/documents", tags=["documents"] )

@app.get("/")
def read_root():
    return {
        "status": "ok",
        "message": "API is running",
        "environment": settings.env
        }