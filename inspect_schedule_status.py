import sqlite3
from pathlib import Path

db_path = Path("instance/quests.db")
db = sqlite3.connect(db_path)
db.row_factory = sqlite3.Row

print("========== БРОНИРОВАНИЯ НА 15.12.2026 ==========")
rows = db.execute("""
    SELECT
        b.id AS booking_id,
        b.booking_status,
        b.payment_status,
        b.started_at,
        b.completed_at,
        b.actual_duration_minutes,
        ts.start_at,
        q.name AS quest_name,
        c.full_name AS customer_name
    FROM bookings b
    JOIN time_slots ts ON ts.id = b.slot_id
    JOIN quests q ON q.id = ts.quest_id
    JOIN customers c ON c.id = b.customer_id
    WHERE date(ts.start_at) = '2026-12-15'
    ORDER BY ts.start_at
""").fetchall()

for row in rows:
    print(dict(row))

print("\n========== ЗАПРОС РАСПИСАНИЯ В APP.PY ==========")
source = Path("app.py").read_text(encoding="utf-8-sig")
start = source.find('@app.route("/schedule")')

if start != -1:
    end = source.find('@app.route(', start + 1)
    print(source[start:end if end != -1 else None])
else:
    print("Маршрут /schedule не найден.")

db.close()
