from pathlib import Path
import shutil

schema_path = Path("app/schema.sql")
database_path = Path("instance/quests.db")
backup_path = Path("instance/quests_initial_backup.db")

schema = schema_path.read_text(encoding="utf-8-sig")

old = "slot_id INTEGER NOT NULL UNIQUE,"
new = "slot_id INTEGER NOT NULL,"

if schema.count(old) != 1:
    raise RuntimeError("Не удалось найти исходное ограничение slot_id.")

schema = schema.replace(old, new, 1)

index_sql = """
 
CREATE UNIQUE INDEX IF NOT EXISTS idx_active_booking_slot
ON bookings(slot_id)
WHERE booking_status IN ('pending', 'confirmed');
"""

if "idx_active_booking_slot" not in schema:
    schema += index_sql

schema_path.write_text(schema, encoding="utf-8")

if database_path.exists():
    shutil.copy2(database_path, backup_path)
    database_path.unlink()

print("Схема исправлена.")
print("Резервная копия сохранена:", backup_path)

