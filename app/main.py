from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.api.routes import router
from app.services.search import search_service

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Load data on startup
    await search_service.load_data()
    yield
    # Clean up resources if needed
    pass

app = FastAPI(
    title="Minimal Search Engine",
    description="A simple search engine API built with FastAPI",
    version="1.0.0",
    lifespan=lifespan
)

app.include_router(router)

@app.get("/health")
async def health_check():
    return {"status": "ok", "indexed_docs": len(search_service.documents)}
