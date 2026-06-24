import sys
import os
from datetime import date, datetime, timezone, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import SessionLocal
from app.models.menu import Menu, MenuDish
from app.models.dish import Dish
from app.models.user import User

def seed_today():
    db = SessionLocal()
    try:
        today = date.today()
        meals = ["breakfast", "lunch", "dinner"]
        
        dishes = db.query(Dish).all()
        if len(dishes) < 3:
            print("Not enough dishes in DB. Run seed_db.py first.")
            return

        total_students = db.query(User).filter(User.role == "student", User.is_active == True).count()
        created = 0

        for i, meal in enumerate(meals):
            existing = db.query(Menu).filter(Menu.date == today, Menu.meal_type == meal).first()
            if existing:
                print(f"Menu for {meal} today already exists. Updating status to 'open'.")
                existing.status = "open"
                continue

            # Set deadline to end of day
            deadline = datetime.combine(today, time(23, 59)).replace(tzinfo=timezone.utc)
            
            menu = Menu(
                date=today,
                meal_type=meal,
                status="open",
                optout_deadline=deadline,
                total_registered=total_students
            )
            db.add(menu)
            db.flush()

            # Attach a random dish
            db.add(MenuDish(menu_id=menu.id, dish_id=dishes[i].id))
            created += 1
            print(f"Created {meal} menu for today.")
        
        db.commit()
        if created > 0:
            print("Successfully generated menus for today!")

    finally:
        db.close()

if __name__ == "__main__":
    seed_today()
