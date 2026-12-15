from pathlib import Path
import shutil

path = Path("app.py")
source = path.read_text(encoding="utf-8-sig")

route_start = source.find('@app.route("/schedule")')

if route_start == -1:
    raise SystemExit("Маршрут /schedule не найден.")

route_end = source.find('@app.route(', route_start + 1)

if route_end == -1:
    route_end = len(source)

route = source[route_start:route_end]

old = "AND b.booking_status IN ('pending', 'confirmed')"
new = "AND b.booking_status IN ('pending', 'confirmed', 'completed')"

if old not in route:
    if new in route:
        print("Исправление уже присутствует в маршруте /schedule.")
        raise SystemExit(0)

    raise SystemExit("Исходная строка не найдена. Файл не изменён.")

backup = Path("app.py.before_schedule_route_fix.bak")
shutil.copy2(path, backup)

route = route.replace(old, new, 1)
source = source[:route_start] + route + source[route_end:]

path.write_text(source, encoding="utf-8")

print("Маршрут /schedule успешно исправлен.")
print("Теперь он учитывает completed.")
print(f"Резервная копия: {backup}")

print("\nПроверка:")
for line in route.splitlines():
    if "b.booking_status IN" in line:
        print(line.strip())
