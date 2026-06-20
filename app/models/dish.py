
from datetime import datetime

from sqlalchemy import String, Integer, Float, Boolean, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Dish(Base):
    __tablename__ = "dishes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    category: Mapped[str] = mapped_column(String(50), nullable=False)  # 'main_course', 'side', 'dessert', 'beverage'
    is_vegetarian: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    popularity_score: Mapped[float] = mapped_column(Float, default=0.5)  # 0.0 to 1.0
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    # Relationship to menu_dishes junction table
    menu_dishes = relationship("MenuDish", back_populates="dish")
