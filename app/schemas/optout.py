from datetime import datetime
from typing import Optional

from pydantic import BaseModel

from app.schemas.menu import MenuResponse


class OptoutCreate(BaseModel):
    menu_id: int
    reason: Optional[str] = None


class OptoutResponse(BaseModel):
    id: int
    user_id: int
    menu_id: int
    reason: Optional[str]
    opted_out_at: datetime
    credits_awarded: int
    
    # We include the menu details in the response so the frontend can display what they opted out of
    menu: Optional[MenuResponse] = None

    class Config:
        from_attributes = True
