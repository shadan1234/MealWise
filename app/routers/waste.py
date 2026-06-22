from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models.user import User
from app.schemas.waste import WasteLogCreate, WasteLogResponse
from app.services import waste_service
from app.core.dependencies import get_current_user, require_role

router = APIRouter(prefix="/api/waste", tags=["Waste Tracking"])


@router.post("/", response_model=WasteLogResponse, status_code=status.HTTP_201_CREATED)
def log_meal_waste(
    waste_in: WasteLogCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("staff"))
):
    """Log food waste for a meal. Restricted to Kitchen Staff."""
    return waste_service.log_waste(
        db=db,
        menu_id=waste_in.menu_id,
        prepared_kg=waste_in.food_prepared_kg,
        consumed_kg=waste_in.food_consumed_kg,
        logged_by_user=current_user,
        notes=waste_in.notes
    )
