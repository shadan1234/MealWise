# This is the dataset your Random Forest model trains on.

from datetime import date, datetime

from sqlalchemy import String, Integer, Float, Boolean, Date, DateTime, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class AttendanceLog(Base):
    __tablename__ = "attendance_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    menu_id: Mapped[int] = mapped_column(ForeignKey("menus.id", ondelete="CASCADE"), unique=True, nullable=False)
    date: Mapped[date] = mapped_column(Date, nullable=False)
    meal_type: Mapped[str] = mapped_column(String(20), nullable=False)
    day_of_week: Mapped[int] = mapped_column(Integer, nullable=False)  # 0=Monday, 6=Sunday
    is_weekend: Mapped[bool] = mapped_column(Boolean, nullable=False)
    total_students: Mapped[int] = mapped_column(Integer, nullable=False)
    total_optouts: Mapped[int] = mapped_column(Integer, nullable=False)
    predicted_attendance: Mapped[int | None] = mapped_column(Integer, nullable=True)
    actual_attendance: Mapped[int | None] = mapped_column(Integer, nullable=True)
    prediction_error: Mapped[float | None] = mapped_column(Float, nullable=True)
    avg_dish_popularity: Mapped[float | None] = mapped_column(Float, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    menu = relationship("Menu", back_populates="attendance_log")
