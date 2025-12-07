from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from app.database import engine
from app.models import Base  # ✅ Правильно: Base в models.py
from app.api import auth, transactions
from fastapi.responses import RedirectResponse
import asyncio

app = FastAPI(
    title="API для учета личных финансов",
    description="Курсовая работа по Python. Учет доходов и расходов по категориям с JWT-аутентификацией.",
    version="1.0.0"
)

# Создание таблиц при старте
@app.on_event("startup")
async def startup():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

app.include_router(auth.router)
app.include_router(transactions.router)

# Раздача статики (веб-интерфейс)
app.mount("/static", StaticFiles(directory="app/static"), name="static")

@app.get("/", include_in_schema=False)
async def root():
    return RedirectResponse(url="/static/index.html")