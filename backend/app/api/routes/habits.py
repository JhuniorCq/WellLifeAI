from fastapi import APIRouter, HTTPException

from app.schemas.habits import HabitRecordCreate, HabitRecordResponse
from app.services.habits import save_habit_record


router = APIRouter(tags=["Habits"])


@router.post("/habits", response_model=HabitRecordResponse)
def create_habit_record(request: HabitRecordCreate):
    try:
        return save_habit_record(
            habit_type=request.habit_type,
            value=request.value,
            unit=request.unit,
            notes=request.notes
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
