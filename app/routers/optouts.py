from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models.user import User
from app.schemas.optout import OptoutCreate, OptoutResponse
from app.services import optout_service
from app.core.dependencies import get_current_user

router = APIRouter(prefix="/api/optouts", tags=["Opt-Outs"])


@router.post("/", response_model=OptoutResponse, status_code=status.HTTP_201_CREATED)
def opt_out(
    optout_in: OptoutCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Opt-out of a meal to earn credits."""
    return optout_service.create_optout(db, current_user, optout_in.menu_id, optout_in.reason)


@router.delete("/{optout_id}", status_code=status.HTTP_204_NO_CONTENT)
def cancel_optout(
    optout_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Cancel an opt-out (refunds credits back to the system)."""
    optout_service.cancel_optout(db, current_user, optout_id)
    return None


@router.get("/me", response_model=List[OptoutResponse])
def get_my_optouts(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get history of all meals you have opted out of."""
    return optout_service.get_user_optouts(db, current_user.id)
