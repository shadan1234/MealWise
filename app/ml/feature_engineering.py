import pandas as pd
from typing import List
from app.models.attendance_log import AttendanceLog

def build_feature_matrix(logs: List[AttendanceLog]) -> pd.DataFrame:
    """
    Converts a list of AttendanceLog objects into a mathematical feature matrix (DataFrame)
    suitable for Machine Learning algorithms.
    """
    data = []
    for log in logs:
        data.append({
            "day_of_week": log.day_of_week,
            "meal_type": log.meal_type,
            "is_weekend": int(log.is_weekend),  # Convert boolean to integer (1 or 0)
            "total_students": log.total_students,
            "total_optouts": log.total_optouts,
            "avg_dish_popularity": log.avg_dish_popularity,
            "actual_attendance": log.actual_attendance  # Target Variable (y)
        })
    
    df = pd.DataFrame(data)
    
    # One-Hot Encoding for 'meal_type'
    # This mathematically converts a categorical string ("breakfast", "lunch", "dinner") 
    # into a matrix of 1s and 0s (e.g., meal_type_breakfast = 1, meal_type_lunch = 0)
    df = pd.get_dummies(df, columns=["meal_type"], drop_first=False)
    
    # Safety Check: Ensure all expected one-hot columns exist. 
    # If a dataset happens to only contain lunch/dinner, we must still create the breakfast column = 0.
    expected_columns = ['meal_type_breakfast', 'meal_type_lunch', 'meal_type_dinner']
    for col in expected_columns:
        if col not in df.columns:
            df[col] = 0
            
    # Convert pandas boolean output from get_dummies to raw integers (1s and 0s)
    for col in expected_columns:
        df[col] = df[col].astype(int)

    return df
