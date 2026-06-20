# Each row = one student opting out of one meal.

from datetime import datetime

from sqlalchemy import String, Integer, DateTime, ForeignKey, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Optout(Base):
    __tablename__ = "optouts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    menu_id: Mapped[int] = mapped_column(ForeignKey("menus.id", ondelete="CASCADE"), nullable=False)
    reason: Mapped[str | None] = mapped_column(String(200), nullable=True)
    opted_out_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    credits_awarded: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    # 🧠 DESIGN DECISION: UNIQUE(user_id, menu_id) prevents double opt-outs at the DATABASE level.
    # Even if two requests arrive simultaneously, the DB rejects the second one.
    # This is the same principle as unique trade IDs in trading systems.
    __table_args__ = (UniqueConstraint("user_id", "menu_id", name="uq_user_menu_optout"),)

    # Relationships
    user = relationship("User", back_populates="optouts")
    menu = relationship("Menu", back_populates="optouts")
