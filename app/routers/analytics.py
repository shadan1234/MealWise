from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.services import analytics_service
from app.schemas import analytics as schemas
from app.core.dependencies import require_role

# Admin access only for the high-level analytics dashboard
router = APIRouter(prefix="/api/analytics", tags=["Analytics"])

@router.get("/dashboard", response_model=schemas.DashboardData)
def get_dashboard(db: Session = Depends(get_db), current_user = Depends(require_role("admin"))):
    """Get the high-level stats for today, this week, and this month."""
    return analytics_service.get_dashboard_data(db)

@router.get("/waste-trend", response_model=schemas.WasteTrendResponse)
def get_waste_trend(days: int = 30, db: Session = Depends(get_db), current_user = Depends(require_role("admin"))):
    """Get the time-series data of waste percentage over the last N days."""
    data = analytics_service.get_waste_trend(db, days=days)
    return {"data": data}

@router.get("/prediction-accuracy", response_model=schemas.PredictionAccuracy)
def get_prediction_accuracy(db: Session = Depends(get_db), current_user = Depends(require_role("admin"))):
    """Get the historical performance metrics of the ML Random Forest model."""
    return analytics_service.get_prediction_accuracy(db)
