from sqlalchemy import select, delete, update
from sqlalchemy.ext.asyncio import AsyncSession
from app.models import User, Transaction
from app.schemas import TransactionCreate, TransactionUpdate

async def create_transaction(db: AsyncSession, transaction: TransactionCreate, user_id: int):
    db_transaction = Transaction(**transaction.model_dump(), user_id=user_id)
    db.add(db_transaction)
    await db.commit()
    await db.refresh(db_transaction)
    return db_transaction

async def get_transactions(db: AsyncSession, user_id: int, skip: int = 0, limit: int = 100):
    result = await db.execute(
        select(Transaction).where(Transaction.user_id == user_id).offset(skip).limit(limit)
    )
    return result.scalars().all()

async def get_transaction(db: AsyncSession, transaction_id: int, user_id: int):
    result = await db.execute(
        select(Transaction).where(Transaction.id == transaction_id, Transaction.user_id == user_id)
    )
    return result.scalars().first()

async def update_transaction(db: AsyncSession, transaction_id: int, transaction: TransactionUpdate, user_id: int):
    stmt = (
        update(Transaction)
        .where(Transaction.id == transaction_id, Transaction.user_id == user_id)
        .values(**transaction.model_dump())
        .returning(Transaction)
    )
    result = await db.execute(stmt)
    await db.commit()
    return result.fetchone()

async def delete_transaction(db: AsyncSession, transaction_id: int, user_id: int):
    stmt = delete(Transaction).where(Transaction.id == transaction_id, Transaction.user_id == user_id)
    result = await db.execute(stmt)
    await db.commit()
    return result.rowcount > 0