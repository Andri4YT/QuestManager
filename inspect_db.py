import sqlite3

connection = sqlite3.connect("instance/quests.db")
cursor = connection.cursor()

tables = cursor.execute("""
    SELECT name
    FROM sqlite_master
    WHERE type = 'table'
    ORDER BY name
""").fetchall()

for (table_name,) in tables:
    print(f"\n========== {table_name} ==========")

    columns = cursor.execute(
        f"PRAGMA table_info({table_name})"
    ).fetchall()

    for column in columns:
        print(
            f"Поле: {column[1]:25} "
            f"Тип: {column[2]:15} "
            f"Обязательное: {bool(column[3])} "
            f"Ключ: {column[5]}"
        )

connection.close()
