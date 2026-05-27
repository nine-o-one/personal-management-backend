import uuid
from datetime import datetime, date
from decimal import Decimal
from typing import List, Optional
from sqlalchemy import String, DateTime, Date, Numeric, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func
from app.models.base import Base

class FinanceCategory(Base):
    __tablename__ = "finance_categories"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    type: Mapped[str] = mapped_column(String(20), default="expense") # income, expense, both
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    # Relationships
    subcategories: Mapped[List["FinanceSubcategory"]] = relationship(
        back_populates="category", cascade="all, delete-orphan"
    )
    transactions: Mapped[List["FinanceTransaction"]] = relationship(
        back_populates="category"
    )

    __table_args__ = (
        UniqueConstraint("user_id", "name", name="uq_user_category_name"),
    )

    def to_dict(self):
        return {
            "id": str(self.id),
            "user_id": str(self.user_id),
            "name": self.name,
            "type": self.type,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }


class FinanceSubcategory(Base):
    __tablename__ = "finance_subcategories"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    category_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("finance_categories.id", ondelete="CASCADE"), nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    # Relationships
    category: Mapped["FinanceCategory"] = relationship(back_populates="subcategories")
    transactions: Mapped[List["FinanceTransaction"]] = relationship(back_populates="subcategory")

    __table_args__ = (
        UniqueConstraint("category_id", "name", name="uq_category_subcategory_name"),
    )

    def to_dict(self):
        return {
            "id": str(self.id),
            "category_id": str(self.category_id),
            "name": self.name,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }


class FinanceTransaction(Base):
    __tablename__ = "finance_transactions"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    type: Mapped[str] = mapped_column(String(20), nullable=False) # income, expense
    category_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("finance_categories.id", ondelete="RESTRICT"), nullable=False, index=True)
    subcategory_id: Mapped[Optional[uuid.UUID]] = mapped_column(ForeignKey("finance_subcategories.id", ondelete="SET NULL"), nullable=True, index=True)
    transaction_date: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    payment_method: Mapped[str] = mapped_column(String(50), nullable=False) # cash, credit_card, debit_card, bank_transfer
    description: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now())

    # Relationships
    category: Mapped["FinanceCategory"] = relationship(back_populates="transactions")
    subcategory: Mapped[Optional["FinanceSubcategory"]] = relationship(back_populates="transactions")

    def to_dict(self):
        return {
            "id": str(self.id),
            "user_id": str(self.user_id),
            "amount": float(self.amount),
            "type": self.type,
            "category_id": str(self.category_id),
            "category_name": self.category.name if self.category else None,
            "subcategory_id": str(self.subcategory_id) if self.subcategory_id else None,
            "subcategory_name": self.subcategory.name if self.subcategory else None,
            "transaction_date": self.transaction_date.isoformat() if self.transaction_date else None,
            "payment_method": self.payment_method,
            "description": self.description,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None
        }
