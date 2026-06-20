
from datetime import datetime

from sqlalchemy import Integer, Float, Text, DateTime, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class WasteLog(Base):
    __tablename__ = "waste_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    menu_id: Mapped[int] = mapped_column(ForeignKey("menus.id", ondelete="CASCADE"), unique=True, nullable=False)
    food_prepared_kg: Mapped[float] = mapped_column(Float, nullable=False)
    food_consumed_kg: Mapped[float] = mapped_column(Float, nullable=False)
    food_wasted_kg: Mapped[float] = mapped_column(Float, nullable=False)
    waste_percentage: Mapped[float] = mapped_column(Float, nullable=False)
    logged_by: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    logged_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    menu = relationship("Menu", back_populates="waste_log")
