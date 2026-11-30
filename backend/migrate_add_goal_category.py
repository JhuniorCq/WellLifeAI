
from sqlalchemy import text

from app.database.connection import engine


def migrate():
    with engine.begin() as connection:
        columns = connection.execute(
            text("PRAGMA table_info(wellness_goals)")
        ).fetchall()

        column_names = [column[1] for column in columns]

        if "category" in column_names:
            print("La columna category ya existe.")
            return

        connection.execute(
            text("""
                ALTER TABLE wellness_goals
                ADD COLUMN category VARCHAR(50)
                NOT NULL DEFAULT 'wellbeing'
            """)
        )

        print("Columna category agregada correctamente.")


if __name__ == "__main__":
    migrate()
