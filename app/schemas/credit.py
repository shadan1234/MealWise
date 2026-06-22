from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class CreditTransactionResponse(BaseModel):
    id: int
    amount: int
    transaction_type: str
    description: Optional[str]
    menu_id: Optional[int]
    created_at: datetime

    class Config:
        from_attributes = True


class CreditBalanceResponse(BaseModel):
    balance: int
