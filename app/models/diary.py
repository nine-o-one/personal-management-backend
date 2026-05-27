import uuid
from datetime import datetime, date
from decimal import Decimal
from typing import Optional
from sqlalchemy import String, DateTime, Date, Numeric, ForeignKey, JSON, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func
from app.models.base import Base

class DiaryEntry(Base):
    __tablename__ = "diary_entries"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    entry_date: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    title: Mapped[Optional[str]] = mapped_column(String(200), nullable=True)
    content: Mapped[str] = mapped_column(nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now())

    # Relationships
    analysis: Mapped[Optional["DiaryAnalysis"]] = relationship(
        back_populates="entry", cascade="all, delete-orphan", uselist=False
    )

    __table_args__ = (
        UniqueConstraint("user_id", "entry_date", name="uq_user_entry_date"),
    )

    def to_dict(self):
        return {
            "id": str(self.id),
            "user_id": str(self.user_id),
            "entry_date": self.entry_date.isoformat() if self.entry_date else None,
            "title": self.title,
            "content": self.content,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "analysis": self.analysis.to_dict() if self.analysis else None
        }


class DiaryAnalysis(Base):
    __tablename__ = "diary_analysis"

    entry_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("diary_entries.id", ondelete="CASCADE"), primary_key=True
    )
    sentiment: Mapped[str] = mapped_column(String(20), nullable=False) # positive, neutral, negative
    sentiment_score: Mapped[Decimal] = mapped_column(Numeric(3, 2), nullable=False) # between -1.00 and 1.00
    classification_category: Mapped[str] = mapped_column(String(100), nullable=False) # e.g. Work, Family, Personal, Health
    keywords: Mapped[list] = mapped_column(JSON, nullable=False) # array of tags/keywords
    analyzed_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    # Relationships
    entry: Mapped["DiaryEntry"] = relationship(back_populates="analysis")

    def to_dict(self):
        return {
            "entry_id": str(self.entry_id),
            "sentiment": self.sentiment,
            "sentiment_score": float(self.sentiment_score),
            "classification_category": self.classification_category,
            "keywords": self.keywords,
            "analyzed_at": self.analyzed_at.isoformat() if self.analyzed_at else None
        }
