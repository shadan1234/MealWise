from datetime import date

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.menu import Menu, MenuDish
from app.models.dish import Dish
from app.models.user import User
from app.schemas.menu import MenuCreate
from app.services.prediction_service import predict_attendance

# Valid status transitions: current_status -> allowed next statuses
VALID_TRANSITIONS = {
    "upcoming": ["open"],
    "open": ["locked"],
    "locked": ["serving"],
    "serving": ["completed"],
}


def create_menu(db: Session, menu_in: MenuCreate) -> dict:
    """Create a new menu, link dishes, set total_registered from active student count."""

    # Check for duplicate menu (same date + meal_type)
    existing = db.query(Menu).filter(
        Menu.date == menu_in.date,
        Menu.meal_type == menu_in.meal_type,
    ).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Menu for {menu_in.meal_type} on {menu_in.date} already exists.",
        )

    # Validate that all dish_ids exist
    dishes = db.query(Dish).filter(Dish.id.in_(menu_in.dish_ids)).all()
    if len(dishes) != len(menu_in.dish_ids):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="One or more dish IDs are invalid.",
        )

    # Count active students for total_registered
    total_students = db.query(User).filter(
        User.role == "student", User.is_active == True
    ).count()

    db_menu = Menu(
        date=menu_in.date,
        meal_type=menu_in.meal_type,
        optout_deadline=menu_in.optout_deadline,
        total_registered=total_students,
    )
    db.add(db_menu)
    db.flush()  # get the menu id without committing yet

    # Link dishes to menu via junction table
    for dish in dishes:
        db.add(MenuDish(menu_id=db_menu.id, dish_id=dish.id))

    db.commit()
    db.refresh(db_menu)

    return _menu_to_response(db_menu)


def get_menu_by_id(db: Session, menu_id: int) -> dict:
    """Fetch a single menu with its dishes."""
    menu = db.query(Menu).filter(Menu.id == menu_id).first()
    if not menu:
        raise HTTPException(status_code=404, detail="Menu not found")
    return _menu_to_response(menu)


def get_menus_by_date(db: Session, target_date: date) -> list:
    """Fetch all menus for a specific date."""
    menus = db.query(Menu).filter(Menu.date == target_date).order_by(Menu.meal_type).all()
    return [_menu_to_response(m) for m in menus]


def update_menu_status(db: Session, menu_id: int, new_status: str) -> dict:
    """Advance menu through its lifecycle with validation."""
    menu = db.query(Menu).filter(Menu.id == menu_id).first()
    if not menu:
        raise HTTPException(status_code=404, detail="Menu not found")

    allowed = VALID_TRANSITIONS.get(menu.status, [])
    if new_status not in allowed:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot change status from '{menu.status}' to '{new_status}'. "
                   f"Allowed: {allowed}",
        )

    menu.status = new_status
    db.commit()
    db.refresh(menu)
    
    # If the menu is now locked (opt-out deadline passed), automatically run ML prediction
    if new_status == "locked":
        try:
            predict_attendance(db, menu.id)
            db.refresh(menu)
        except Exception as e:
            # We don't want to crash the status update if the ML model isn't trained yet
            print(f"Warning: ML Prediction failed for menu {menu.id}. Error: {e}")

    return _menu_to_response(menu)


def _menu_to_response(menu: Menu) -> dict:
    """Convert a Menu ORM object to a response dict with nested dishes."""
    dishes = [md.dish for md in menu.menu_dishes]
    return {
        "id": menu.id,
        "date": menu.date,
        "meal_type": menu.meal_type,
        "status": menu.status,
        "optout_deadline": menu.optout_deadline,
        "total_registered": menu.total_registered,
        "predicted_attendance": menu.predicted_attendance,
        "actual_attendance": menu.actual_attendance,
        "dishes": dishes,
    }
