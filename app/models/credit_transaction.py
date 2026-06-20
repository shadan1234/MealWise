# 🧠 DESIGN DECISION: This parallels a trade settlement ledger — every movement is recorded.

from datetime import datetime

from sqlalchemy import String, Integer, Text, DateTime, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class CreditTransaction(Base):
    __tablename__ = "credit_transactions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    amount: Mapped[int] = mapped_column(Integer, nullable=False)  # positive=credit, negative=debit
    transaction_type: Mapped[str] = mapped_column(String(30), nullable=False)
    # types: 'optout_credit', 'noshow_penalty', 'monthly_settlement'
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    menu_id: Mapped[int | None] = mapped_column(ForeignKey("menus.id"), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    user = relationship("User", back_populates="credit_transactions")
