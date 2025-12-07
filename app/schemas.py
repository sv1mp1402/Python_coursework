from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class UserCreate(BaseModel):
    username: str
    password: str

class UserOut(BaseModel):
    id: int
    username: str

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str

class TransactionCreate(BaseModel):
    amount: float
    category: str
    type: str  # "income" или "expense"
    description: Optional[str] = None

class TransactionUpdate(TransactionCreate):
    pass

class TransactionOut(TransactionCreate):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True

class TokenData(BaseModel):
    username: Optional[str] = None