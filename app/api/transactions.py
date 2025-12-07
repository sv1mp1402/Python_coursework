from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.schemas import TransactionCreate, TransactionOut, TransactionUpdate
from app.crud import create_transaction, get_transactions, get_transaction, update_transaction, delete_transaction
from app.auth import get_current_user
from app.models import User

router = APIRouter(prefix="/transactions", tags=["transactions"])

@router.post("/", response_model=TransactionOut, summary="Создать новую транзакцию")
async def create_new_transaction(
    transaction: TransactionCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return await create_transaction(db, transaction, current_user.id)

@router.get("/", response_model=list[TransactionOut], summary="Получить все транзакции пользователя")
async def read_transactions(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return await get_transactions(db, current_user.id)

@router.get("/{transaction_id}", response_model=TransactionOut, summary="Получить транзакцию по ID")
async def read_transaction(
    transaction_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    transaction = await get_transaction(db, transaction_id, current_user.id)
    if not transaction:
        raise HTTPException(status_code=404, detail="Transaction not found")
    return transaction

@router.put("/{transaction_id}", response_model=TransactionOut, summary="Обновить транзакцию")
async def update_transaction_endpoint(
    transaction_id: int,
    transaction: TransactionUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    updated = await update_transaction(db, transaction_id, transaction, current_user.id)
    if not updated:
        raise HTTPException(status_code=404, detail="Transaction not found")
    return updated

@router.delete("/{transaction_id}", summary="Удалить транзакцию")
async def delete_transaction_endpoint(
    transaction_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    success = await delete_transaction(db, transaction_id, current_user.id)
    if not success:
        raise HTTPException(status_code=404, detail="Transaction not found")
    return {"detail": "Transaction deleted"}