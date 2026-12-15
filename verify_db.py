import sqlite3
from pathlib import Path

db_path = Path("instance/quests.db")

with sqlite3.connect(db_path) as connection:
    connection.execute("PRAGMA foreign_keys = ON")

    tables = connection.execute("""
        SELECT name
        FROM sqlite_master
        WHERE type = 'table'
        AND name NOT LIKE 'sqlite_%'
        ORDER BY name
    """).fetchall()

    roles = connection.execute("""
        SELECT id, name FROM roles ORDER BY id
    """).fetchall()

    foreign_keys = connection.execute("""
        PRAGMA foreign_key_check
    """).fetchall()

print("========== TABLES ==========")
for table in tables:
    print(table[0])

print(f"\nВсего таблиц: {len(tables)}")

print("\n========== ROLES ==========")
for role in roles:
    print(f"{role[0]}: {role[1]}")

print("\n========== FOREIGN KEY CHECK ==========")
print("Ошибок связей:", len(foreign_keys))
print(foreign_keys if foreign_keys else "Связи в порядке")
