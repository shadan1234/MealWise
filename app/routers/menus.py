from datetime import date

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.menu import MenuCreate, MenuResponse, MenuStatusUpdate
from app.services import menu_service
from app.core.dependencies import require_role

router = APIRouter(prefix="/api/menus", tags=["Menus"])


@router.post("/", response_model=MenuResponse, status_code=201)
def create_menu(
    menu_in: MenuCreate,
    db: Session = Depends(get_db),
    current_user=Depends(require_role("admin")),
):
    """Create a menu for a specific date and meal. Admin only."""
    return menu_service.create_menu(db, menu_in)


@router.get("/today", response_model=list[MenuResponse])
def get_today_menus(db: Session = Depends(get_db)):
    """Get all menus for today."""
    return menu_service.get_menus_by_date(db, date.today())


@router.get("/{menu_id}", response_model=MenuResponse)
def get_menu(menu_id: int, db: Session = Depends(get_db)):
    """Get a specific menu by ID."""
    return menu_service.get_menu_by_id(db, menu_id)


@router.put("/{menu_id}/status", response_model=MenuResponse)
def update_status(
    menu_id: int,
    body: MenuStatusUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(require_role("staff")),
):
    """Update menu status (advance lifecycle). Staff/Admin only."""
    return menu_service.update_menu_status(db, menu_id, body.status)
