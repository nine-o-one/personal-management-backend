import uuid
from datetime import datetime, date
from decimal import Decimal
from typing import List, Optional
from sqlalchemy import String, DateTime, Date, Numeric, ForeignKey, Boolean, JSON, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func
from app.models.base import Base

class HealthExercise(Base):
    __tablename__ = "health_exercises"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False, index=True)
    category: Mapped[str] = mapped_column(String(50), nullable=False) # chest, back, legs, shoulders, arms, core, cardio
    machine_name: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    notes: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)

    # Relationships
    gym_sets: Mapped[List["HealthGymSet"]] = relationship(back_populates="exercise")

    def to_dict(self):
        return {
            "id": str(self.id),
            "name": self.name,
            "category": self.category,
            "machine_name": self.machine_name,
            "notes": self.notes
        }


class HealthGymSession(Base):
    __tablename__ = "health_gym_sessions"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    date: Mapped[datetime] = mapped_column(DateTime, nullable=False, index=True)
    duration_minutes: Mapped[Optional[int]] = mapped_column(nullable=True)
    notes: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)

    # Relationships
    gym_sets: Mapped[List["HealthGymSet"]] = relationship(
        back_populates="session", cascade="all, delete-orphan", order_by="HealthGymSet.set_number"
    )

    def to_dict(self):
        return {
            "id": str(self.id),
            "user_id": str(self.user_id),
            "date": self.date.isoformat() if self.date else None,
            "duration_minutes": self.duration_minutes,
            "notes": self.notes,
            "gym_sets": [s.to_dict() for s in self.gym_sets]
        }


class HealthGymSet(Base):
    __tablename__ = "health_gym_sets"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    session_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("health_gym_sessions.id", ondelete="CASCADE"), nullable=False, index=True)
    exercise_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("health_exercises.id", ondelete="RESTRICT"), nullable=False, index=True)
    set_number: Mapped[int] = mapped_column(nullable=False)
    weight: Mapped[Decimal] = mapped_column(Numeric(6, 2), nullable=False) # weight in kg or lbs
    repetitions: Mapped[int] = mapped_column(nullable=False)
    rpe: Mapped[Optional[int]] = mapped_column(nullable=True) # Rate of Perceived Exertion (1-10)
    notes: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    # Relationships
    session: Mapped["HealthGymSession"] = relationship(back_populates="gym_sets")
    exercise: Mapped["HealthExercise"] = relationship(back_populates="gym_sets")

    def to_dict(self):
        return {
            "id": str(self.id),
            "session_id": str(self.session_id),
            "exercise_id": str(self.exercise_id),
            "exercise_name": self.exercise.name if self.exercise else None,
            "set_number": self.set_number,
            "weight": float(self.weight),
            "repetitions": self.repetitions,
            "rpe": self.rpe,
            "notes": self.notes
        }


class HealthShoe(Base):
    __tablename__ = "health_shoes"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    brand: Mapped[str] = mapped_column(String(50), nullable=False)
    purchase_date: Mapped[date] = mapped_column(Date, nullable=False)
    current_distance_km: Mapped[Decimal] = mapped_column(Numeric(7, 2), default=Decimal("0.00"))
    retired: Mapped[bool] = mapped_column(Boolean, default=False)

    # Relationships
    cardio_activities: Mapped[List["HealthCardioActivity"]] = relationship(back_populates="shoe")

    def to_dict(self):
        return {
            "id": str(self.id),
            "user_id": str(self.user_id),
            "name": self.name,
            "brand": self.brand,
            "purchase_date": self.purchase_date.isoformat() if self.purchase_date else None,
            "current_distance_km": float(self.current_distance_km),
            "retired": self.retired
        }


class HealthCardioActivity(Base):
    __tablename__ = "health_cardio_activities"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    type: Mapped[str] = mapped_column(String(50), nullable=False, index=True) # running, trail_running, cycling, hiking
    date: Mapped[datetime] = mapped_column(DateTime, nullable=False, index=True)
    distance_km: Mapped[Decimal] = mapped_column(Numeric(6, 3), nullable=False)
    duration_seconds: Mapped[int] = mapped_column(nullable=False)
    elevation_gain_m: Mapped[Decimal] = mapped_column(Numeric(6, 1), default=Decimal("0.0"))
    avg_heart_rate: Mapped[Optional[int]] = mapped_column(nullable=True)
    max_heart_rate: Mapped[Optional[int]] = mapped_column(nullable=True)
    perceived_effort: Mapped[Optional[int]] = mapped_column(nullable=True) # scale 1-10
    shoe_id: Mapped[Optional[uuid.UUID]] = mapped_column(ForeignKey("health_shoes.id", ondelete="SET NULL"), nullable=True, index=True)
    gps_route_data: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True) # stores points, maps, track stats
    notes: Mapped[Optional[str]] = mapped_column(String(1000), nullable=True)

    # Relationships
    shoe: Mapped[Optional["HealthShoe"]] = relationship(back_populates="cardio_activities")

    def to_dict(self):
        return {
            "id": str(self.id),
            "user_id": str(self.user_id),
            "type": self.type,
            "date": self.date.isoformat() if self.date else None,
            "distance_km": float(self.distance_km),
            "duration_seconds": self.duration_seconds,
            "elevation_gain_m": float(self.elevation_gain_m),
            "avg_heart_rate": self.avg_heart_rate,
            "max_heart_rate": self.max_heart_rate,
            "perceived_effort": self.perceived_effort,
            "shoe_id": str(self.shoe_id) if self.shoe_id else None,
            "shoe_name": self.shoe.name if self.shoe else None,
            "gps_route_data": self.gps_route_data,
            "notes": self.notes
        }
