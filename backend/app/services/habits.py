from typing import Literal

from app.database.connection import SessionLocal
from app.database.models import HabitRecord


HabitType = Literal["sleep", "physical_activity", "hydration", "wellbeing"]


def save_habit_record(
    habit_type: HabitType,
    value: float,
    unit: str,
    notes: str | None = None
) -> dict:
    """Valida y guarda un registro de hábito en la base compartida."""
    expected_units = {
        "sleep": "hours",
        "physical_activity": "minutes",
        "hydration": "ml",
        "wellbeing": "score"
    }

    if habit_type not in expected_units:
        raise ValueError("El tipo de hábito no es válido.")
    if value <= 0:
        raise ValueError("El valor debe ser mayor que cero.")
    if unit != expected_units[habit_type]:
        raise ValueError(
            f"La unidad para {habit_type} debe ser "
            f"{expected_units[habit_type]}."
        )
    if habit_type == "wellbeing" and value > 5:
        raise ValueError("La puntuación de bienestar debe estar entre 1 y 5.")

    db = SessionLocal()
    try:
        record = HabitRecord(
            habit_type=habit_type,
            value=value,
            unit=unit,
            notes=notes
        )
        db.add(record)
        db.commit()
        db.refresh(record)
        return {
            "success": True,
            "message": "Registro guardado correctamente.",
            "record": {
                "id": record.id,
                "habit_type": record.habit_type,
                "value": record.value,
                "unit": record.unit,
                "recorded_at": record.recorded_at.isoformat()
            }
        }
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()
