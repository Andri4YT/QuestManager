import sqlite3
from pathlib import Path

root = Path(__file__).resolve().parent
source = (root / "app.py").read_text(encoding="utf-8-sig")

print("========== SQL В APP.PY ==========")
start = source.find('@app.route("/schedule")')
end = source.find('@app.route(', start + 1)
route = source[start:end if end != -1 else None]

for line in route.splitlines():
    if "booking_status" in line or "LEFT JOIN bookings" in line:
        print(line.strip())

print("\n========== ПРОВЕРКА ЗАПРОСА ==========")
db = sqlite3.connect(root / "instance" / "quests.db")
db.row_factory = sqlite3.Row

rows = db.execute("""
    SELECT
        ts.id AS slot_id,
        ts.start_at,
        q.name AS quest_name,
        b.id AS booking_id,
        b.booking_status,
        c.full_name AS customer_name
    FROM time_slots AS ts
    JOIN quests AS q ON q.id = ts.quest_id
    LEFT JOIN bookings AS b
        ON b.slot_id = ts.id
        AND b.booking_status IN ('pending', 'confirmed', 'completed')
    LEFT JOIN customers AS c ON c.id = b.customer_id
    WHERE date(ts.start_at) = '2026-12-15'
    ORDER BY ts.start_at, q.name
""").fetchall()

for row in rows:
    if row["start_at"].endswith("T10:00"):
        print(dict(row))

print("\n========== ФАЙЛЫ ==========")
print("app.py:", (root / "app.py").resolve())
print("База:", (root / "instance" / "quests.db").resolve())

db.close()
