import sqlite3
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
DATABASE_PATH = BASE_DIR / "instance" / "quests.db"
SCHEMA_PATH = BASE_DIR / "app" / "schema.sql"


def initialize_database():
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)

    schema = SCHEMA_PATH.read_text(encoding="utf-8-sig")

    with sqlite3.connect(DATABASE_PATH) as connection:
        connection.execute("PRAGMA foreign_keys = ON")
        connection.executescript(schema)

        roles = [
            ("Кассир",),
            ("Оператор",),
            ("Старший оператор",),
            ("Администратор",),
        ]

        connection.executemany(
            "INSERT OR IGNORE INTO roles (name) VALUES (?)",
            roles
        )

    print("База данных успешно создана!")
    print(f"Путь: {DATABASE_PATH}")


if __name__ == "__main__":
    initialize_database()
