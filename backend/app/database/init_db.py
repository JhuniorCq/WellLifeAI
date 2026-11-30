from app.database.base import Base
from app.database.connection import engine

# Importamos los modelos para que SQLAlchemy los registre
from app.database import models


def init_db():
    Base.metadata.create_all(bind=engine)
