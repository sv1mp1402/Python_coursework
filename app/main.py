from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse
from sqladmin import Admin, ModelView
from app.database import engine
from app.models import User, Transaction
from app.auth import get_password_hash

# Создаём FastAPI-приложение
app = FastAPI(
    title="FinanceQwen — Учёт личных финансов",
    description="Курсовая работа по Python",
    version="1.0.0"
)

# Инициализируем админ-панель
admin = Admin(app, engine)

# === Админка для пользователей ===
class UserAdmin(ModelView, model=User):
    column_list = [User.id, User.username]  # Что показывать в списке
    form_excluded_columns = [User.hashed_password]  # Не редактируем хеш напрямую
    name = "Пользователь"
    name_plural = "Пользователи"
    icon = "fa-solid fa-user"

    # Автоматическое хеширование пароля при создании/редактировании
    async def insert_model(self, request, data):
        if "hashed_password" in data and data["hashed_password"]:
            data["hashed_password"] = get_password_hash(data["hashed_password"])
        return await super().insert_model(request, data)

    async def update_model(self, request, pk, data):
        if "hashed_password" in data and data["hashed_password"]:
            data["hashed_password"] = get_password_hash(data["hashed_password"])
        return await super().update_model(request, pk, data)

# === Админка для транзакций ===
class TransactionAdmin(ModelView, model=Transaction):
    column_list = [
        Transaction.id,
        Transaction.user_id,
        Transaction.amount,
        Transaction.category,
        Transaction.type,
        Transaction.created_at
    ]
    form_excluded_columns = [Transaction.created_at]  # Дата проставляется автоматически
    name = "Транзакция"
    name_plural = "Транзакции"
    icon = "fa-solid fa-money-bill-wave"

# Регистрируем модели в админке
admin.add_view(UserAdmin)
admin.add_view(TransactionAdmin)

# Создание таблиц при старте (если их нет)
@app.on_event("startup")
async def startup():
    async with engine.begin() as conn:
        from app.models import Base
        await conn.run_sync(Base.metadata.create_all)

# Подключаем API-роутеры
from app.api import auth, transactions
app.include_router(auth.router)
app.include_router(transactions.router)

# Раздаём статические файлы (веб-интерфейс)
app.mount("/static", StaticFiles(directory="app/static"), name="static")

# Главная страница → перенаправление на UI
@app.get("/", include_in_schema=False)
def root():
    return RedirectResponse(url="/static/index.html")
