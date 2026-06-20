# 🧠 DESIGN DECISION: Menu has a STATUS LIFECYCLE — this mirrors order lifecycles in trading systems

from datetime import date, datetime

from sqlalchemy import String, Integer, Date, DateTime, ForeignKey, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Menu(Base):
    __tablename__ = "menus"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    date: Mapped[date] = mapped_column(Date, nullable=False)
    meal_type: Mapped[str] = mapped_column(String(20), nullable=False)  # 'breakfast', 'lunch', 'dinner'

    # Status lifecycle: upcoming → open → locked → serving → completed
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="upcoming")

    optout_deadline: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    total_registered: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    predicted_attendance: Mapped[int | None] = mapped_column(Integer, nullable=True)
    actual_attendance: Mapped[int | None] = mapped_column(Integer, nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Unique constraint: one menu per date+meal_type
    __table_args__ = (UniqueConstraint("date", "meal_type", name="uq_menu_date_meal"),)

    # Relationships
    menu_dishes = relationship("MenuDish", back_populates="menu", cascade="all, delete-orphan")
    optouts = relationship("Optout", back_populates="menu")
    waste_log = relationship("WasteLog", back_populates="menu", uselist=False)  # one-to-one
    attendance_log = relationship("AttendanceLog", back_populates="menu", uselist=False)  # one-to-one


class MenuDish(Base):
    """Junction table: which dishes are in which menu (many-to-many)."""
    __tablename__ = "menu_dishes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    menu_id: Mapped[int] = mapped_column(ForeignKey("menus.id", ondelete="CASCADE"), nullable=False)
    dish_id: Mapped[int] = mapped_column(ForeignKey("dishes.id", ondelete="CASCADE"), nullable=False)

    __table_args__ = (UniqueConstraint("menu_id", "dish_id", name="uq_menu_dish"),)

    # Relationships
    menu = relationship("Menu", back_populates="menu_dishes")
    dish = relationship("Dish", back_populates="menu_dishes")
