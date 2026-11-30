import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

from typing import Literal

# Permite importar los modelos y la conexión del backend.
BACKEND_DIR = Path(__file__).resolve().parents[1] / "backend"
sys.path.insert(0, str(BACKEND_DIR))

from mcp.server.fastmcp import FastMCP

from app.database.connection import SessionLocal
from app.database.models import (
    HabitRecord,
    UserPreference,
    GoalProgress,
    WellnessGoal,
)

# Crear el servidor MCP.
mcp = FastMCP("WellLife MCP Server")

# --------------------------------------------------
# TOOL 1: Consultar registros de hábitos
# --------------------------------------------------

@mcp.tool()
def get_habit_records(
    habit_type: str | None = None,
    limit: int = 20
) -> list[dict]:
    """
    Consulta los registros de hábitos del usuario.
    Puede filtrar por tipo de hábito y limitar la cantidad de resultados.
    """

    if limit < 1 or limit > 100:
        raise ValueError("El límite debe estar entre 1 y 100.")

    db = SessionLocal()

    try:
        query = db.query(HabitRecord)

        if habit_type:
            query = query.filter(HabitRecord.habit_type == habit_type)

        records = (
            query
            .order_by(HabitRecord.recorded_at.desc())
            .limit(limit)
            .all()
        )

        return [
            {
                "id": record.id,
                "habit_type": record.habit_type,
                "value": record.value,
                "unit": record.unit,
                "notes": record.notes,
                "recorded_at": record.recorded_at.isoformat()
            }
            for record in records
        ]

    finally:
        db.close()


# --------------------------------------------------
# TOOL 2: Guardar un registro de hábito
# --------------------------------------------------

@mcp.tool()
def save_habit_record(
    habit_type: Literal[
        "sleep",
        "physical_activity",
        "hydration",
        "wellbeing"
    ],
    value: float,
    unit: str,
    notes: str | None = None
) -> dict:
    """
    Guarda un nuevo registro de hábito en la base de datos.
    """

    expected_units = {
        "sleep": "hours",
        "physical_activity": "minutes",
        "hydration": "ml",
        "wellbeing": "score"
    }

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


# --------------------------------------------------
# TOOL 3: Consultar preferencias del usuario
# --------------------------------------------------

@mcp.tool()
def get_user_preferences() -> list[dict]:
    """
    Consulta las preferencias configuradas por el usuario.
    """

    db = SessionLocal()

    try:
        preferences = db.query(UserPreference).all()

        return [
            {
                "id": preference.id,
                "category": preference.category,
                "preference": preference.preference
            }
            for preference in preferences
        ]

    finally:
        db.close()


# --------------------------------------------------
# TOOL 4: Consultar historial de bienestar
# --------------------------------------------------

@mcp.tool()
def get_wellness_history(days: int = 7) -> dict:
    """
    Consulta los registros de hábitos y el progreso de objetivos
    correspondientes a los últimos días indicados.
    """

    if days < 1 or days > 90:
        raise ValueError("El periodo debe estar entre 1 y 90 días.")

    db = SessionLocal()

    try:
        start_date = datetime.now(timezone.utc) - timedelta(days=days)

        habit_records = (
            db.query(HabitRecord)
            .filter(HabitRecord.recorded_at >= start_date)
            .order_by(HabitRecord.recorded_at.desc())
            .all()
        )

        progress_records = (
            db.query(GoalProgress, WellnessGoal.title)
            .join(
                WellnessGoal,
                GoalProgress.goal_id == WellnessGoal.id
            )
            .filter(GoalProgress.recorded_at >= start_date)
            .order_by(GoalProgress.recorded_at.desc())
            .all()
        )

        return {
            "period_days": days,
            "habit_records": [
                {
                    "habit_type": record.habit_type,
                    "value": record.value,
                    "unit": record.unit,
                    "recorded_at": record.recorded_at.isoformat()
                }
                for record in habit_records
            ],
            "goal_progress": [
                {
                    "goal_title": title,
                    "progress_value": progress.progress_value,
                    "notes": progress.notes,
                    "recorded_at": progress.recorded_at.isoformat()
                }
                for progress, title in progress_records
            ]
        }

    finally:
        db.close()

@mcp.tool()
def get_wellness_goals() -> list[dict]:
    """Consulta los objetivos de bienestar registrados."""

    db = SessionLocal()

    try:
        goals = (
            db.query(WellnessGoal)
            .order_by(WellnessGoal.created_at.desc())
            .all()
        )

        return [
            {
                "id": goal.id,
                "title": goal.title,
                "description": goal.description,
                "category": goal.category,
                "frequency": goal.frequency,
                "status": goal.status,
                "created_at": (
                    goal.created_at.isoformat()
                    if goal.created_at
                    else None
                )
            }
            for goal in goals
        ]

    finally:
        db.close()

@mcp.tool()
def save_wellness_goal(
    title: str,
    description: str,
    category: Literal[
        "sleep",
        "physical_activity",
        "hydration",
        "wellbeing"
    ],
    frequency: str
) -> dict:
    """Guarda un objetivo de bienestar previamente aprobado por el usuario."""

    if not title.strip():
        raise ValueError("El título del objetivo es obligatorio.")

    if not description.strip():
        raise ValueError("La descripción del objetivo es obligatoria.")

    if not frequency.strip():
        raise ValueError("La frecuencia del objetivo es obligatoria.")

    db = SessionLocal()

    try:
        goal = WellnessGoal(
            title=title.strip(),
            description=description.strip(),
            category=category,
            frequency=frequency.strip(),
            status="active"
        )

        db.add(goal)
        db.commit()
        db.refresh(goal)

        return {
            "message": "Objetivo de bienestar guardado correctamente.",
            "goal": {
                "id": goal.id,
                "title": goal.title,
                "description": goal.description,
                "category": goal.category,
                "frequency": goal.frequency,
                "status": goal.status,
                "created_at": (
                    goal.created_at.isoformat()
                    if goal.created_at
                    else None
                )
            }
        }

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()

# --------------------------------------------------
# Iniciar servidor MCP
# --------------------------------------------------

if __name__ == "__main__":
    mcp.run(transport="stdio")