from datetime import datetime
from typing import Optional
from pydantic import BaseModel


class WasteLogCreate(BaseModel):
    menu_id: int
    food_prepared_kg: float
    food_consumed_kg: float
    notes: Optional[str] = None


class WasteLogResponse(BaseModel):
    id: int
    menu_id: int
    food_prepared_kg: float
    food_consumed_kg: float
    food_wasted_kg: float
    waste_percentage: float
    logged_by: int
    notes: Optional[str]
    logged_at: datetime

    class Config:
        from_attributes = True


class WasteSummary(BaseModel):
    total_prepared_kg: float
    total_consumed_kg: float
    total_wasted_kg: float
    avg_waste_percentage: float
    total_meals_tracked: int
