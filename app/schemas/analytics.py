from pydantic import BaseModel
from typing import List, Optional

class DailyStats(BaseModel):
    meals_served: int
    meals_remaining: int
    total_optouts_today: int
    avg_waste_today_pct: float

class WeeklyStats(BaseModel):
    avg_waste_pct: float
    total_meals: int
    most_popular_dish: Optional[str]
    least_popular_dish: Optional[str]
    total_credits_distributed: int

class MonthlyStats(BaseModel):
    avg_waste_pct: float
    waste_trend: List[float]
    total_food_saved_kg: float
    estimated_money_saved: float

class DashboardData(BaseModel):
    today: DailyStats
    this_week: WeeklyStats
    this_month: MonthlyStats

class WasteTrendDataPoint(BaseModel):
    date: str
    waste_pct: float
    meal_count: int

class WasteTrendResponse(BaseModel):
    data: List[WasteTrendDataPoint]

class PopularDish(BaseModel):
    name: str
    popularity: float
    avg_attendance_when_served: float

class PopularDishesResponse(BaseModel):
    dishes: List[PopularDish]

class PredictionAccuracy(BaseModel):
    total_predictions: int
    avg_error_pct: float
    within_5pct_accuracy: float
    within_10pct_accuracy: float
    trend: str
