from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.services import prediction_service
from app.core.dependencies import require_role

router = APIRouter(prefix="/api/predictions", tags=["Predictions"])

@router.get("/{menu_id}")
def get_prediction(menu_id: int, db: Session = Depends(get_db)):
    """Get the ML predicted attendance for a specific menu."""
    return prediction_service.predict_attendance(db, menu_id)

@router.post("/retrain")
def retrain_model(current_user = Depends(require_role("admin"))):
    """Trigger the Machine Learning training pipeline manually. Admin only."""
    return prediction_service.trigger_retrain()
