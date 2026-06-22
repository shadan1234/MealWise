from pydantic import BaseModel
from typing import Optional


class DishBase(BaseModel):
    name: str
    category: str   # 'main_course', 'side', 'dessert', 'beverage'
    is_vegetarian: bool = True


class DishCreate(DishBase):
    pass


class DishResponse(DishBase):
    id: int
    popularity_score: float

    class Config:
        from_attributes = True
