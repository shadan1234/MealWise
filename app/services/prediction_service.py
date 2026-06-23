import os
import joblib
import pandas as pd
from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.menu import Menu
from app.ml.train import train_model

MODEL_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "models")
MODEL_PATH = os.path.join(MODEL_DIR, "attendance_predictor.joblib")

def load_model_data():
    if not os.path.exists(MODEL_PATH):
        raise HTTPException(status_code=503, detail="Machine Learning model not trained yet.")
    return joblib.load(MODEL_PATH)

def predict_attendance(db: Session, menu_id: int) -> dict:
    """Uses the trained Machine Learning model to predict actual attendance."""
    menu = db.query(Menu).filter(Menu.id == menu_id).first()
    if not menu:
        raise HTTPException(status_code=404, detail="Menu not found")
        
    # Build the exact same features we used during training
    day_of_week = menu.date.weekday()
    is_weekend = int(day_of_week >= 5)
    
    # In a real app, you'd calculate average popularity from the menu_dishes relationship.
    # We will mock it as 0.75 for the prediction as a placeholder.
    avg_dish_popularity = 0.75
    
    # Get current optouts
    current_optouts = len(menu.optouts) if menu.optouts else 0
    
    # Create a 1-row Feature Matrix (DataFrame) for prediction
    data = {
        "day_of_week": [day_of_week],
        "is_weekend": [is_weekend],
        "total_students": [menu.total_registered],
        "total_optouts": [current_optouts],
        "avg_dish_popularity": [avg_dish_popularity],
    }
    
    df = pd.DataFrame(data)
    
    # Add One-Hot Encoded meal_type columns manually
    df["meal_type_breakfast"] = 0
    df["meal_type_lunch"] = 0
    df["meal_type_dinner"] = 0
    
    # Switch the correct one-hot column to 1
    target_col = f"meal_type_{menu.meal_type}"
    if target_col in df.columns:
        df[target_col] = 1
    
    # Load Model and its expected Feature shape
    model_data = load_model_data()
    model = model_data["model"]
    feature_columns = model_data["feature_columns"]
    
    # Ensure all required columns exist in exactly the same order as training
    for col in feature_columns:
        if col not in df.columns:
            df[col] = 0
            
    df = df[feature_columns]  # Reorder columns to match exactly
    
    # Predict (Returns a NumPy array, we take the first element)
    predicted_value = model.predict(df)[0]
    
    # Ensure prediction is mathematically logical (not more than registered minus optouts)
    max_possible = menu.total_registered - current_optouts
    prediction = int(min(predicted_value, max_possible))
    
    # Save the prediction to the database menu row
    menu.predicted_attendance = prediction
    db.commit()
    
    return {
        "menu_id": menu.id,
        "date": menu.date,
        "meal_type": menu.meal_type,
        "total_registered": menu.total_registered,
        "current_optouts": current_optouts,
        "predicted_attendance": prediction
    }

def trigger_retrain():
    """Admin function to retrain the ML model on demand."""
    train_model()
    return {"message": "Model retrained successfully."}
