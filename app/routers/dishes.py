from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.dish import Dish
from app.schemas.dish import DishCreate, DishResponse
from app.core.dependencies import get_current_user, require_role

router = APIRouter(prefix="/api/dishes", tags=["Dishes"])


@router.post("/", response_model=DishResponse, status_code=status.HTTP_201_CREATED)
def create_dish(
    dish_in: DishCreate,
    db: Session = Depends(get_db),
    current_user=Depends(require_role("admin")),
):
    """Create a new dish. Admin only."""
    db_dish = Dish(
        name=dish_in.name,
        category=dish_in.category,
        is_vegetarian=dish_in.is_vegetarian,
    )
    db.add(db_dish)
    db.commit()
    db.refresh(db_dish)
    return db_dish


@router.get("/", response_model=List[DishResponse])
def list_dishes(db: Session = Depends(get_db)):
    """List all dishes."""
    return db.query(Dish).all()


@router.get("/{dish_id}", response_model=DishResponse)
def get_dish(dish_id: int, db: Session = Depends(get_db)):
    """Get a single dish by ID."""
    dish = db.query(Dish).filter(Dish.id == dish_id).first()
    if not dish:
        raise HTTPException(status_code=404, detail="Dish not found")
    return dish
