import sqlite3
from pathlib import Path

db_path = Path("instance/quests.db")
connection = sqlite3.connect(db_path)
connection.row_factory = sqlite3.Row

queries = {
    "ШАБЛОНЫ РАСПИСАНИЯ": """
        SELECT * FROM schedule_templates
    """,
    "ПРИВЯЗКИ РАСПИСАНИЯ К КВЕСТАМ": """
        SELECT
            qs.*,
            q.name AS quest_name,
            st.name AS template_name
        FROM quest_schedules qs
        JOIN quests q ON q.id = qs.quest_id
        JOIN schedule_templates st ON st.id = qs.template_id
        ORDER BY q.name, qs.weekday
    """,
    "ПРИМЕРЫ СЕАНСОВ": """
        SELECT
            q.name AS quest_name,
            ts.start_at,
            ts.end_at,
            ts.is_active
        FROM time_slots ts
        JOIN quests q ON q.id = ts.quest_id
        ORDER BY ts.start_at
        LIMIT 15
    """,
    "КОЛИЧЕСТВО СЕАНСОВ ПО КВЕСТАМ": """
        SELECT q.name, COUNT(ts.id) AS slots_count
        FROM quests q
        LEFT JOIN time_slots ts ON ts.quest_id = q.id
        GROUP BY q.id
        ORDER BY q.name
    """
}

for title, query in queries.items():
    print(f"\n========== {title} ==========")
    rows = connection.execute(query).fetchall()

    if not rows:
        print("Записей нет.")
        continue

    for row in rows:
        print(dict(row))

connection.close()
