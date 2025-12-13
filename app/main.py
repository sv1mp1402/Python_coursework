from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse
from sqladmin import Admin, ModelView
from app.database import engine
from app.models import User, Transaction
from app.auth import get_password_hash

app = FastAPI(
    title="FinanceQwen — Учёт личных финансов",
    description="Курсовая работа по Python",
    version="1.0.0"
)

# Подключаем админку
admin = Admin(app, engine)

# Представление для User
class UserAdmin(ModelView, model=User):
    column_list = [User.id, User.username]
    form_excluded_columns = [User.hashed_password]  # не редактируем пароль напрямую
    can_create = True
    can_edit = True
    can_delete = True
    name = "Пользователь"
    name_plural = "Пользователи"

    async def insert_model(self, request, data):
        # Хешируем пароль при создании
        if "hashed_password" in data:
            data["hashed_password"] = get_password_hash(data["hashed_password"])
        return await super().insert_model(request, data)

    async def update_model(self, request, pk, data):
        # Хешируем пароль при обновлении
        if "hashed_password" in data:
            data["hashed_password"] = get_password_hash(data["hashed_password"])
        return await super().update_model(request, pk, data)

# Представление для Transaction
class TransactionAdmin(ModelView, model=Transaction):
    column_list = [Transaction.id, Transaction.user_id, Transaction.amount, Transaction.category, Transaction.type, Transaction.created_at]
    form_excluded_columns = [Transaction.created_at]
    can_create = True
    can_edit = True
    can_delete = True
    name = "Транзакция"
    name_plural = "Транзакции"

# Регистрируем модели
admin.add_view(UserAdmin)
admin.add_view(TransactionAdmin)

# Создаём таблицы при старте
@app.on_event("startup")
async def startup():
    from sqlalchemy.ext.asyncio import AsyncSession
    async with engine.begin() as conn:
        await conn.run_sync(User.metadata.create_all)
        await conn.run_sync(Transaction.metadata.create_all)

# Подключаем роутеры
from app.api import auth, transactions
app.include_router(auth.router)
app.include_router(transactions.router)

# Раздаём статику
app.mount("/static", StaticFiles(directory="app/static"), name="static")

@app.get("/", include_in_schema=False)
def root():
    return RedirectResponse(url="/static/index.html")
