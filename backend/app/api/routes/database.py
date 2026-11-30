from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.database.connection import get_db

router = APIRouter(
    prefix="/database",
    tags=["Database"]
)

@router.get("/health")
def database_health(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))

        return {
            "status": "ok",
            "database": "SQLite",
            "message": "Conexión con la base de datos exitosa"
        }

    except Exception:
        raise HTTPException(
            status_code=503,
            detail="No se pudo conectar con la base de datos"
        )
