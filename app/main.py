from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers.todos import router as todos_router
from app.auth.auth_router import router as auth_router

from app.database.db import engine
from app.database.models import Base

app = FastAPI(title="To Do List API", version="1.0")

# Creează tabelele în PostgreSQL
Base.metadata.create_all(bind=engine)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(todos_router)

@app.get("/healthz")
async def health_check():
    return {"status": "ok"}