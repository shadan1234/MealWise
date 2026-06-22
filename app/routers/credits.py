from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models.user import User
from app.schemas.credit import CreditTransactionResponse, CreditBalanceResponse
from app.services import credit_service
from app.core.dependencies import get_current_user

router = APIRouter(prefix="/api/credits", tags=["Credits Economy"])


@router.get("/balance", response_model=CreditBalanceResponse)
def get_my_balance(
    current_user: User = Depends(get_current_user)
):
    """Get your current credit balance."""
    # Since current_user is always fresh from the DB via the dependency, 
    # we can just read the attribute directly!
    return {"balance": current_user.credits}


@router.get("/history", response_model=List[CreditTransactionResponse])
def get_my_history(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get the full ledger of your credit earnings and deductions."""
    return credit_service.get_user_credit_history(db, current_user.id)
