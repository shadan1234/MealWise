from datetime import datetime, timezone

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.optout import Optout
from app.models.menu import Menu
from app.models.user import User
from app.models.notification import Notification
from app.services import credit_service
from app.config import get_settings

settings = get_settings()

def create_optout(db: Session, user: User, menu_id: int, reason: str = None) -> Optout:
    """Opt a user out of a specific meal."""
    # 1. Fetch Menu
    menu = db.query(Menu).filter(Menu.id == menu_id).first()
    if not menu:
        raise HTTPException(status_code=404, detail="Menu not found")
        
    # 2. Check Deadline
    now = datetime.now(timezone.utc)
    if now > menu.optout_deadline:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Opt-out deadline has passed for this meal."
        )
        
    # 2.5 Check Menu Status
    if menu.status != "open":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot opt out. Menu is currently {menu.status}."
        )
        
    # 3. Check if already opted out
    existing = db.query(Optout).filter(Optout.user_id == user.id, Optout.menu_id == menu_id).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You have already opted out of this meal."
        )
        
    # 4. Award credits using the credit service
    credits_to_award = settings.OPTOUT_CREDIT_AMOUNT
    credit_service.award_credit(
        db=db, 
        user=user, 
        amount=credits_to_award, 
        transaction_type="optout_reward", 
        description=f"Reward for opting out of {menu.meal_type} on {menu.date}",
        menu_id=menu.id
    )
    
    # 5. Create Optout record
    optout = Optout(
        user_id=user.id,
        menu_id=menu_id,
        reason=reason,
        credits_awarded=credits_to_award
    )
    db.add(optout)
    
    # 5.5 Send an in-app notification
    db.add(Notification(
        user_id=user.id,
        title="Opt-Out Successful",
        message=f"You successfully opted out of {menu.meal_type.capitalize()} on {menu.date}. {credits_to_award} credits have been added to your balance."
    ))
    
    # 6. Update predicted attendance dynamically
    # Attendance = Total Registered students - number of students who opted out
    current_optouts = db.query(Optout).filter(Optout.menu_id == menu_id).count()
    menu.predicted_attendance = menu.total_registered - (current_optouts + 1)
    
    db.commit()
    db.refresh(optout)
    return optout


def cancel_optout(db: Session, user: User, optout_id: int) -> None:
    """Cancel an opt-out (user decided they DO want to eat)."""
    optout = db.query(Optout).filter(Optout.id == optout_id, Optout.user_id == user.id).first()
    if not optout:
        raise HTTPException(status_code=404, detail="Optout record not found")
        
    menu = optout.menu
    
    # 1. Check deadline
    now = datetime.now(timezone.utc)
    if now > menu.optout_deadline:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Deadline has passed. Cannot cancel opt-out."
        )
        
    # 2. Check if user has enough credits to refund
    if user.credits < optout.credits_awarded:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Not enough credits to cancel opt-out. You have already spent the reward."
        )
        
    # 3. Deduct credits
    credit_service.deduct_credit(
        db=db,
        user=user,
        amount=optout.credits_awarded,
        transaction_type="optout_cancellation",
        description=f"Refunded credits for cancelling opt-out of {menu.meal_type} on {menu.date}",
        menu_id=menu.id
    )
    
    # 4. Update predicted attendance
    current_optouts = db.query(Optout).filter(Optout.menu_id == menu.id).count()
    menu.predicted_attendance = menu.total_registered - (current_optouts - 1)
    
    # 5. Delete optout
    db.delete(optout)
    db.commit()


def get_user_optouts(db: Session, user_id: int) -> list[Optout]:
    """Get all optouts for a user."""
    return db.query(Optout).filter(Optout.user_id == user_id).order_by(Optout.opted_out_at.desc()).all()
