from sqlalchemy.orm import Session
from sqlalchemy import func, cast, Float, and_
from datetime import datetime, timedelta, date

from app.models.menu import Menu
from app.models.waste_log import WasteLog
from app.models.optout import Optout
from app.models.dish import Dish
from app.models.credit_transaction import CreditTransaction
from app.models.attendance_log import AttendanceLog


def get_dashboard_data(db: Session) -> dict:
    """Aggregates high-level metrics for the Admin Dashboard."""
    today = date.today()
    start_of_week = today - timedelta(days=today.weekday())
    start_of_month = today.replace(day=1)

    # --- TODAY STATS ---
    today_menus = db.query(Menu).filter(Menu.date == today).all()
    meals_served = sum(1 for m in today_menus if m.status == "completed")
    meals_remaining = len(today_menus) - meals_served
    
    total_optouts_today = db.query(func.count(Optout.id)).join(Menu).filter(Menu.date == today).scalar() or 0
    
    avg_waste_today = db.query(func.avg(WasteLog.waste_percentage)).join(Menu).filter(
        Menu.date == today
    ).scalar() or 0.0

    # --- THIS WEEK STATS ---
    weekly_waste = db.query(func.avg(WasteLog.waste_percentage)).join(Menu).filter(
        Menu.date >= start_of_week
    ).scalar() or 0.0
    
    weekly_meals = db.query(func.count(Menu.id)).filter(
        Menu.date >= start_of_week, Menu.status == "completed"
    ).scalar() or 0

    # For simplicity, we query the highest and lowest popularity score directly from the Dish table
    most_pop = db.query(Dish).order_by(Dish.popularity_score.desc()).first()
    least_pop = db.query(Dish).order_by(Dish.popularity_score.asc()).first()
    
    credits_distributed = db.query(func.sum(CreditTransaction.amount)).filter(
        CreditTransaction.created_at >= start_of_week,
        CreditTransaction.amount > 0
    ).scalar() or 0

    # --- THIS MONTH STATS ---
    monthly_waste = db.query(func.avg(WasteLog.waste_percentage)).join(Menu).filter(
        Menu.date >= start_of_month
    ).scalar() or 0.0
    
    # Calculate total food saved (Assume baseline waste was 25%. Food saved = (25% - current_waste%) * total_prepared)
    total_prepared_month = db.query(func.sum(WasteLog.food_prepared_kg)).join(Menu).filter(
        Menu.date >= start_of_month
    ).scalar() or 0.0
    
    baseline_waste_kg = total_prepared_month * 0.25
    actual_waste_kg = db.query(func.sum(WasteLog.food_wasted_kg)).join(Menu).filter(
        Menu.date >= start_of_month
    ).scalar() or 0.0
    
    food_saved_kg = max(0.0, baseline_waste_kg - actual_waste_kg)
    estimated_money_saved = food_saved_kg * 50  # Assuming 50 rupees per kg of food

    return {
        "today": {
            "meals_served": meals_served,
            "meals_remaining": meals_remaining,
            "total_optouts_today": total_optouts_today,
            "avg_waste_today_pct": round(avg_waste_today, 1)
        },
        "this_week": {
            "avg_waste_pct": round(weekly_waste, 1),
            "total_meals": weekly_meals,
            "most_popular_dish": most_pop.name if most_pop else None,
            "least_popular_dish": least_pop.name if least_pop else None,
            "total_credits_distributed": credits_distributed
        },
        "this_month": {
            "avg_waste_pct": round(monthly_waste, 1),
            "waste_trend": [], # Simplified for dashboard
            "total_food_saved_kg": round(food_saved_kg, 1),
            "estimated_money_saved": round(estimated_money_saved, 2)
        }
    }

def get_waste_trend(db: Session, days: int = 30) -> list:
    """Returns daily average waste percentage for the last N days."""
    start_date = date.today() - timedelta(days=days)
    
    results = db.query(
        Menu.date,
        func.avg(WasteLog.waste_percentage).label("avg_waste"),
        func.count(WasteLog.id).label("meal_count")
    ).join(WasteLog).filter(
        Menu.date >= start_date
    ).group_by(Menu.date).order_by(Menu.date).all()
    
    return [
        {
            "date": r.date.strftime("%Y-%m-%d"),
            "waste_pct": round(r.avg_waste, 1),
            "meal_count": r.meal_count
        }
        for r in results
    ]

def get_prediction_accuracy(db: Session) -> dict:
    """Calculates how accurate our ML model has been historically."""
    logs = db.query(AttendanceLog).filter(
        AttendanceLog.predicted_attendance.isnot(None),
        AttendanceLog.actual_attendance.isnot(None)
    ).all()
    
    if not logs:
        return {
            "total_predictions": 0,
            "avg_error_pct": 0.0,
            "within_5pct_accuracy": 0.0,
            "within_10pct_accuracy": 0.0,
            "trend": "unknown"
        }
        
    total = len(logs)
    within_5 = 0
    within_10 = 0
    total_error_pct = 0.0
    
    for log in logs:
        # absolute percentage error
        if log.actual_attendance > 0:
            error_pct = abs(log.predicted_attendance - log.actual_attendance) / log.actual_attendance * 100
        else:
            error_pct = 0
            
        total_error_pct += error_pct
        if error_pct <= 5.0:
            within_5 += 1
        if error_pct <= 10.0:
            within_10 += 1
            
    return {
        "total_predictions": total,
        "avg_error_pct": round(total_error_pct / total, 1),
        "within_5pct_accuracy": round((within_5 / total) * 100, 1),
        "within_10pct_accuracy": round((within_10 / total) * 100, 1),
        "trend": "stable"
    }
