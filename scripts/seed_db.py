"""
Seed script: populates the database with sample users and dishes for testing.
Run: python -m scripts.seed_db
"""
import sys
import os

# Add project root to path so we can import app modules
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import SessionLocal
from app.models.user import User
from app.models.dish import Dish
from app.core.security import hash_password


USERS = [
    {"email": "admin@mealwise.com", "full_name": "Admin User", "role": "admin", "password": "admin123"},
    {"email": "staff1@mealwise.com", "full_name": "Kitchen Staff 1", "role": "staff", "password": "staff123"},
    {"email": "staff2@mealwise.com", "full_name": "Kitchen Staff 2", "role": "staff", "password": "staff123"},
    {"email": "rahul@college.edu", "full_name": "Rahul Sharma", "role": "student", "password": "student123"},
    {"email": "priya@college.edu", "full_name": "Priya Patel", "role": "student", "password": "student123"},
    {"email": "amit@college.edu", "full_name": "Amit Kumar", "role": "student", "password": "student123"},
    {"email": "sneha@college.edu", "full_name": "Sneha Reddy", "role": "student", "password": "student123"},
    {"email": "rohan@college.edu", "full_name": "Rohan Gupta", "role": "student", "password": "student123"},
    {"email": "ananya@college.edu", "full_name": "Ananya Singh", "role": "student", "password": "student123"},
    {"email": "vikram@college.edu", "full_name": "Vikram Joshi", "role": "student", "password": "student123"},
    {"email": "neha@college.edu", "full_name": "Neha Verma", "role": "student", "password": "student123"},
    {"email": "arjun@college.edu", "full_name": "Arjun Nair", "role": "student", "password": "student123"},
    {"email": "kavya@college.edu", "full_name": "Kavya Iyer", "role": "student", "password": "student123"},
]

DISHES = [
    {"name": "Paneer Butter Masala", "category": "main_course", "is_vegetarian": True, "popularity_score": 0.92},
    {"name": "Dal Tadka", "category": "main_course", "is_vegetarian": True, "popularity_score": 0.75},
    {"name": "Chole Bhature", "category": "main_course", "is_vegetarian": True, "popularity_score": 0.89},
    {"name": "Chicken Curry", "category": "main_course", "is_vegetarian": False, "popularity_score": 0.85},
    {"name": "Rajma Chawal", "category": "main_course", "is_vegetarian": True, "popularity_score": 0.80},
    {"name": "Egg Curry", "category": "main_course", "is_vegetarian": False, "popularity_score": 0.70},
    {"name": "Aloo Gobi", "category": "main_course", "is_vegetarian": True, "popularity_score": 0.55},
    {"name": "Lauki Sabzi", "category": "main_course", "is_vegetarian": True, "popularity_score": 0.31},
    {"name": "Jeera Rice", "category": "side", "is_vegetarian": True, "popularity_score": 0.72},
    {"name": "Roti", "category": "side", "is_vegetarian": True, "popularity_score": 0.78},
    {"name": "Plain Rice", "category": "side", "is_vegetarian": True, "popularity_score": 0.65},
    {"name": "Naan", "category": "side", "is_vegetarian": True, "popularity_score": 0.82},
    {"name": "Raita", "category": "side", "is_vegetarian": True, "popularity_score": 0.60},
    {"name": "Gulab Jamun", "category": "dessert", "is_vegetarian": True, "popularity_score": 0.88},
    {"name": "Kheer", "category": "dessert", "is_vegetarian": True, "popularity_score": 0.74},
    {"name": "Fruit Salad", "category": "dessert", "is_vegetarian": True, "popularity_score": 0.50},
    {"name": "Chai", "category": "beverage", "is_vegetarian": True, "popularity_score": 0.90},
    {"name": "Lassi", "category": "beverage", "is_vegetarian": True, "popularity_score": 0.76},
    {"name": "Jaljeera", "category": "beverage", "is_vegetarian": True, "popularity_score": 0.58},
]


def seed():
    db = SessionLocal()
    try:
        # Seed users
        for user_data in USERS:
            existing = db.query(User).filter(User.email == user_data["email"]).first()
            if existing:
                print(f"  Skipping user {user_data['email']} (already exists)")
                continue
            user = User(
                email=user_data["email"],
                full_name=user_data["full_name"],
                role=user_data["role"],
                hashed_password=hash_password(user_data["password"]),
            )
            db.add(user)
            print(f"  Added user: {user_data['email']} ({user_data['role']})")

        db.commit()
        print(f"Users seeded: {len(USERS)} total\n")

        # Seed dishes
        for dish_data in DISHES:
            existing = db.query(Dish).filter(Dish.name == dish_data["name"]).first()
            if existing:
                print(f"  Skipping dish {dish_data['name']} (already exists)")
                continue
            dish = Dish(**dish_data)
            db.add(dish)
            print(f"  Added dish: {dish_data['name']}")

        db.commit()
        print(f"Dishes seeded: {len(DISHES)} total\n")

        print("Seed complete!")

    finally:
        db.close()


if __name__ == "__main__":
    print("Seeding database...\n")
    seed()
