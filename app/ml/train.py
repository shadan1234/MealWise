import os
import sys
import joblib
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, r2_score

# Add the project root to the python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from app.database import SessionLocal
from app.models.attendance_log import AttendanceLog
from app.ml.feature_engineering import build_feature_matrix

MODEL_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "models")

def train_model():
    print("🧠 Starting Machine Learning Pipeline...")
    
    db = SessionLocal()
    logs = db.query(AttendanceLog).filter(AttendanceLog.actual_attendance.isnot(None)).all()
    db.close()
    
    if not logs:
        print("❌ No attendance logs found in the database. Run the data generator script first.")
        return
        
    print(f"📊 Extracted {len(logs)} records from the database.")
    
    # 1. Feature Engineering
    df = build_feature_matrix(logs)
    
    # 2. Split into Features Matrix (X) and Target Vector (y)
    # 'y' is the independent variable we are trying to predict.
    # 'X' is the matrix of independent features used to make the prediction.
    y = df['actual_attendance']
    X = df.drop(columns=['actual_attendance'])
    
    # Save the exact column order so the prediction API knows what matrix shape to feed the model later
    feature_columns = X.columns.tolist()
    
    # 3. Train-Test Split (80% training data, 20% validation testing data)
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    # 4. Initialize and Train the Model
    # We use a RandomForestRegressor because ensemble decision-tree methods are state-of-the-art for tabular data.
    model = RandomForestRegressor(n_estimators=100, max_depth=10, random_state=42)
    print("⚙️ Training RandomForestRegressor...")
    model.fit(X_train, y_train)
    
    # 5. Evaluate the Model performance on the unseen 20% test data
    predictions = model.predict(X_test)
    mae = mean_absolute_error(y_test, predictions)
    r2 = r2_score(y_test, predictions)
    
    print("\n📈 Model Evaluation Metrics:")
    print(f"Mean Absolute Error (MAE): {mae:.2f} students")
    print(f"R-squared (R²): {r2:.2f}")
    
    # 6. Serialization (Save the Model)
    os.makedirs(MODEL_DIR, exist_ok=True)
    model_path = os.path.join(MODEL_DIR, "attendance_predictor.joblib")
    
    # We serialize a dictionary containing both the model AND the feature shape
    joblib.dump({"model": model, "feature_columns": feature_columns}, model_path)
    print(f"✅ Model successfully saved to {model_path}")

if __name__ == "__main__":
    train_model()
