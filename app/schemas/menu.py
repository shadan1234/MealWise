from datetime import date, datetime
from typing import List, Optional

from pydantic import BaseModel

from app.schemas.dish import DishResponse


class MenuCreate(BaseModel):
    date: date
    meal_type: str          # 'breakfast', 'lunch', 'dinner'
    dish_ids: List[int]
    optout_deadline: datetime


class MenuStatusUpdate(BaseModel):
    status: str             # 'open', 'locked', 'serving', 'completed'


class MenuResponse(BaseModel):
    id: int
    date: date
    meal_type: str
    status: str
    optout_deadline: datetime
    total_registered: int
    predicted_attendance: Optional[int] = None
    actual_attendance: Optional[int] = None
    dishes: List[DishResponse] = []

    class Config:
        from_attributes = True
