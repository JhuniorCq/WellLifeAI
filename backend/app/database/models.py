from datetime import datetime, timezone

from sqlalchemy import (
    String,
    Float,
    Text,
    DateTime,
    ForeignKey
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base

def current_utc_time():
    return datetime.now(timezone.utc)

class HabitRecord(Base):
    __tablename__ = "habit_records"

    id: Mapped[int] = mapped_column(primary_key=True)
    habit_type: Mapped[str] = mapped_column(String(30), nullable=False)
    value: Mapped[float] = mapped_column(Float, nullable=False)
    unit: Mapped[str] = mapped_column(String(30), nullable=False)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    recorded_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=current_utc_time,
        nullable=False
    )

class UserPreference(Base):
    __tablename__ = "user_preferences"

    id: Mapped[int] = mapped_column(primary_key=True)
    category: Mapped[str] = mapped_column(String(50), nullable=False)
    preference: Mapped[str] = mapped_column(Text, nullable=False)

class WellnessGoal(Base):
    __tablename__ = "wellness_goals"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(150), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)

    category: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )

    frequency: Mapped[str] = mapped_column(String(100), nullable=False)
    status: Mapped[str] = mapped_column(
        String(20),
        default="active",
        nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=current_utc_time,
        nullable=False
    )

    progress_records: Mapped[list["GoalProgress"]] = relationship(
        back_populates="goal",
        cascade="all, delete-orphan"
    )

class GoalProgress(Base):
    __tablename__ = "goal_progress"

    id: Mapped[int] = mapped_column(primary_key=True)
    goal_id: Mapped[int] = mapped_column(
        ForeignKey("wellness_goals.id"),
        nullable=False
    )
    progress_value: Mapped[float] = mapped_column(Float, nullable=False)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    recorded_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=current_utc_time,
        nullable=False
    )

    goal: Mapped["WellnessGoal"] = relationship(
        back_populates="progress_records"
    )
