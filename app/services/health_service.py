import uuid
from datetime import datetime, date
from decimal import Decimal
from typing import List, Optional, Dict, Any
from sqlalchemy import select, and_, update
from app.models.health import HealthExercise, HealthGymSession, HealthGymSet, HealthShoe, HealthCardioActivity

class HealthService:
    def __init__(self, db_session_factory):
        self.db_session_factory = db_session_factory

    # Gym Exercises Catalog
    def create_exercise(self, name: str, category: str, machine_name: Optional[str] = None, notes: Optional[str] = None) -> dict:
        with self.db_session_factory() as session:
            existing = session.execute(
                select(HealthExercise).where(HealthExercise.name.ilike(name))
            ).scalar_one_or_none()

            if existing:
                raise ValueError(f"Exercise '{name}' already exists in the catalog.")

            exercise = HealthExercise(
                name=name,
                category=category,
                machine_name=machine_name,
                notes=notes
            )
            session.add(exercise)
            session.commit()
            return exercise.to_dict()

    def get_exercises(self, category: Optional[str] = None) -> List[dict]:
        with self.db_session_factory() as session:
            query = select(HealthExercise)
            if category:
                query = query.where(HealthExercise.category == category)
            exercises = session.execute(query).scalars().all()
            return [e.to_dict() for e in exercises]

    # Gym Sessions & Sets Logging
    def create_gym_session(
        self,
        user_id: uuid.UUID,
        session_date: datetime,
        duration_minutes: Optional[int],
        notes: Optional[str],
        sets_data: List[Dict[str, Any]]
    ) -> dict:
        """
        Creates a gym session and appends its associated sets in a single transaction.
        """
        with self.db_session_factory() as session:
            # Create session
            gym_session = HealthGymSession(
                user_id=user_id,
                date=session_date,
                duration_minutes=duration_minutes,
                notes=notes
            )
            session.add(gym_session)
            session.flush() # Populate gym_session.id

            # Add sets
            for index, set_item in enumerate(sets_data):
                exercise_id = uuid.UUID(str(set_item["exercise_id"]))
                
                # Check if exercise exists
                exercise = session.get(HealthExercise, exercise_id)
                if not exercise:
                    raise ValueError(f"Exercise ID {exercise_id} not found.")

                gym_set = HealthGymSet(
                    session_id=gym_session.id,
                    exercise_id=exercise_id,
                    set_number=set_item.get("set_number", index + 1),
                    weight=Decimal(str(set_item["weight"])),
                    repetitions=int(set_item["repetitions"]),
                    rpe=set_item.get("rpe"),
                    notes=set_item.get("notes")
                )
                session.add(gym_set)

            session.commit()
            session.refresh(gym_session)
            return gym_session.to_dict()

    def get_gym_sessions(self, user_id: uuid.UUID) -> List[dict]:
        with self.db_session_factory() as session:
            query = select(HealthGymSession).where(
                HealthGymSession.user_id == user_id
            ).order_by(HealthGymSession.date.desc())
            sessions = session.execute(query).scalars().all()
            return [s.to_dict() for s in sessions]

    def get_exercise_history(self, user_id: uuid.UUID, exercise_id: uuid.UUID) -> List[dict]:
        """
        Retrieves the weight history (reps, weight, RPE) for a specific exercise or machine,
        ordered chronologically to analyze strength progression.
        """
        with self.db_session_factory() as session:
            query = select(HealthGymSet).join(HealthGymSession).where(
                and_(
                    HealthGymSession.user_id == user_id,
                    HealthGymSet.exercise_id == exercise_id
                )
            ).order_by(HealthGymSession.date.desc(), HealthGymSet.set_number.asc())

            sets = session.execute(query).scalars().all()
            return [
                {
                    "set_id": str(s.id),
                    "session_id": str(s.session_id),
                    "date": s.session.date.isoformat(),
                    "set_number": s.set_number,
                    "weight": float(s.weight),
                    "repetitions": s.repetitions,
                    "rpe": s.rpe,
                    "notes": s.notes
                }
                for s in sets
            ]

    # Running / Cardio Shoes
    def create_shoe(self, user_id: uuid.UUID, name: str, brand: str, purchase_date: date) -> dict:
        with self.db_session_factory() as session:
            shoe = HealthShoe(
                user_id=user_id,
                name=name,
                brand=brand,
                purchase_date=purchase_date
            )
            session.add(shoe)
            session.commit()
            return shoe.to_dict()

    def get_shoes(self, user_id: uuid.UUID, retired: Optional[bool] = None) -> List[dict]:
        with self.db_session_factory() as session:
            query = select(HealthShoe).where(HealthShoe.user_id == user_id)
            if retired is not None:
                query = query.where(HealthShoe.retired == retired)
            shoes = session.execute(query).scalars().all()
            return [s.to_dict() for s in shoes]

    def retire_shoe(self, user_id: uuid.UUID, shoe_id: uuid.UUID) -> bool:
        with self.db_session_factory() as session:
            shoe = session.get(HealthShoe, shoe_id)
            if not shoe or shoe.user_id != user_id:
                return False
            shoe.retired = True
            session.commit()
            return True

    # Cardio / Running Activity Tracking
    def create_cardio_activity(
        self,
        user_id: uuid.UUID,
        activity_type: str,
        activity_date: datetime,
        distance_km: float,
        duration_seconds: int,
        elevation_gain_m: float = 0.0,
        avg_heart_rate: Optional[int] = None,
        max_heart_rate: Optional[int] = None,
        perceived_effort: Optional[int] = None,
        shoe_id: Optional[uuid.UUID] = None,
        gps_route_data: Optional[dict] = None,
        notes: Optional[str] = None
    ) -> dict:
        """
        Logs a running/cardio workout, and updates the accumulated distance of the chosen shoe.
        """
        if distance_km <= 0 or duration_seconds <= 0:
            raise ValueError("Distance and duration must be positive values.")

        with self.db_session_factory() as session:
            # Check shoe validity
            if shoe_id:
                shoe = session.get(HealthShoe, shoe_id)
                if not shoe or shoe.user_id != user_id:
                    raise ValueError("Invalid shoe selected.")
                if shoe.retired:
                    raise ValueError("Cannot log workouts with a retired shoe.")
                # Increment shoe mileage
                shoe.current_distance_km += Decimal(str(distance_km))

            activity = HealthCardioActivity(
                user_id=user_id,
                type=activity_type,
                date=activity_date,
                distance_km=Decimal(str(distance_km)),
                duration_seconds=duration_seconds,
                elevation_gain_m=Decimal(str(elevation_gain_m)),
                avg_heart_rate=avg_heart_rate,
                max_heart_rate=max_heart_rate,
                perceived_effort=perceived_effort,
                shoe_id=shoe_id,
                gps_route_data=gps_route_data,
                notes=notes
            )
            session.add(activity)
            session.commit()
            session.refresh(activity)
            return activity.to_dict()

    def get_cardio_activities(
        self,
        user_id: uuid.UUID,
        activity_type: Optional[str] = None
    ) -> List[dict]:
        with self.db_session_factory() as session:
            query = select(HealthCardioActivity).where(HealthCardioActivity.user_id == user_id)
            if activity_type:
                query = query.where(HealthCardioActivity.type == activity_type)
            
            query = query.order_by(HealthCardioActivity.date.desc())
            activities = session.execute(query).scalars().all()
            return [a.to_dict() for a in activities]
