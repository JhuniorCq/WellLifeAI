from typing import Literal

from pydantic import BaseModel, Field


class HabitRecordCreate(BaseModel):
    habit_type: Literal["sleep", "physical_activity", "hydration", "wellbeing"]
    value: float = Field(gt=0, allow_inf_nan=False)
    unit: Literal["hours", "minutes", "ml", "score"]
    notes: str | None = None


class HabitRecordResult(BaseModel):
    id: int
    habit_type: Literal["sleep", "physical_activity", "hydration", "wellbeing"]
    value: float
    unit: Literal["hours", "minutes", "ml", "score"]
    recorded_at: str


class HabitRecordResponse(BaseModel):
    success: bool
    message: str
    record: HabitRecordResult
