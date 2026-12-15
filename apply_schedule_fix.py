from pathlib import Path
import shutil

path = Path("app.py")
source = path.read_text(encoding="utf-8-sig")

old = "AND b.booking_status IN ('pending', 'confirmed')"
new = "AND b.booking_status IN ('pending', 'confirmed', 'completed')"

count = source.count(old)

if count != 1:
    raise SystemExit(
        f"Ожидалось одно совпадение, найдено: {count}. Файл не изменён."
    )

backup = Path("app.py.before_completed_schedule_fix.bak")
shutil.copy2(path, backup)

source = source.replace(old, new, 1)
path.write_text(source, encoding="utf-8")

print("SQL-запрос успешно исправлен.")
print(f"Резервная копия: {backup}")
print("Новая строка:")
for line in source.splitlines():
    if "b.booking_status IN" in line:
        print(line.strip())
