import sqlite3
from pathlib import Path

root = Path(__file__).resolve().parent

print("========== ПРОВЕРКА app.py ==========")
source = (root / "app.py").read_text(encoding="utf-8-sig")
start = source.find('@app.route("/schedule")')
end = source.find('@app.route(', start + 1)

print(source[start:end if end != -1 else None])

print("\n========== ПРОВЕРКА schedule.html ==========")
template = (root / "app" / "templates" / "schedule.html").read_text(encoding="utf-8-sig")

for line_number, line in enumerate(template.splitlines(), 1):
    if "booking_status" in line or "Завершён" in line or "Забронирован" in line:
        print(f"{line_number}: {line.strip()}")

print("\n========== ПРОВЕРКА БАЗЫ ДАННЫХ ==========")
db = sqlite3.connect(root / "instance" / "quests.db")
db.row_factory = sqlite3.Row

rows = db.execute("""
    SELECT
        b.id,
        b.booking_status,
        ts.start_at,
        q.name AS quest_name,
        c.full_name AS customer_name
    FROM bookings b
    JOIN time_slots ts ON ts.id = b.slot_id
    JOIN quests q ON q.id = ts.quest_id
    JOIN customers c ON c.id = b.customer_id
    WHERE date(ts.start_at) = '2026-12-15'
""").fetchall()

for row in rows:
    print(dict(row))

print("\n========== ПРОВЕРКА ПУТИ ПРОЕКТА ==========")
print(root)
db.close()
