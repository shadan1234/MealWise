from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from app.models.waste_log import WasteLog
from app.models.menu import Menu
from app.models.user import User


def log_waste(
    db: Session, 
    menu_id: int, 
    prepared_kg: float, 
    consumed_kg: float, 
    logged_by_user: User, 
    notes: str = None
) -> WasteLog:
    """Calculate and save food waste for a specific meal."""
    
    # 1. Fetch Menu
    menu = db.query(Menu).filter(Menu.id == menu_id).first()
    if not menu:
        raise HTTPException(status_code=404, detail="Menu not found")
        
    # 2. Check if waste is already logged for this meal
    existing = db.query(WasteLog).filter(WasteLog.menu_id == menu_id).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail="Waste already logged for this menu."
        )
        
    # 3. Prevent logical errors
    if consumed_kg > prepared_kg:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail="Consumed food cannot be greater than prepared food!"
        )
        
    # 4. Calculate exact metrics
    wasted_kg = prepared_kg - consumed_kg
    waste_percentage = (wasted_kg / prepared_kg) * 100 if prepared_kg > 0 else 0
    
    # 5. Save to Database
    waste_log = WasteLog(
        menu_id=menu_id,
        food_prepared_kg=prepared_kg,
        food_consumed_kg=consumed_kg,
        food_wasted_kg=wasted_kg,
        waste_percentage=waste_percentage,
        logged_by=logged_by_user.id,
        notes=notes
    )
    db.add(waste_log)
    
    # 6. Advance the Menu lifecycle status to completed
    menu.status = "completed"
    
    db.commit()
    db.refresh(waste_log)
    return waste_log
