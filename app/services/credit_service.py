from sqlalchemy.orm import Session

from app.models.user import User
from app.models.credit_transaction import CreditTransaction


def award_credit(db: Session, user: User, amount: int, transaction_type: str, description: str = None, menu_id: int = None) -> CreditTransaction:
    """Add credits to a user's account and log the transaction."""
    user.credits += amount
    
    transaction = CreditTransaction(
        user_id=user.id,
        amount=amount,
        transaction_type=transaction_type,
        description=description,
        menu_id=menu_id
    )
    db.add(transaction)
    db.commit()
    db.refresh(transaction)
    return transaction


def deduct_credit(db: Session, user: User, amount: int, transaction_type: str, description: str = None, menu_id: int = None) -> CreditTransaction:
    """Deduct credits from a user's account and log the transaction. 
    Amount should be a positive integer representing the deduction.
    """
    user.credits -= amount
    
    transaction = CreditTransaction(
        user_id=user.id,
        amount=-amount,
        transaction_type=transaction_type,
        description=description,
        menu_id=menu_id
    )
    db.add(transaction)
    db.commit()
    db.refresh(transaction)
    return transaction


def get_user_credit_history(db: Session, user_id: int, limit: int = 50) -> list[CreditTransaction]:
    """Get recent credit transactions for a user."""
    return db.query(CreditTransaction)\
        .filter(CreditTransaction.user_id == user_id)\
        .order_by(CreditTransaction.created_at.desc())\
        .limit(limit)\
        .all()
