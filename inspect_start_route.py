from pathlib import Path

source = Path("app.py").read_text(encoding="utf-8-sig")

start = source.find('@app.route("/operations/<int:booking_id>/start")')

if start == -1:
    print("Маршрут запуска не найден.")
else:
    end = source.find('@app.route(', start + 1)
    print(source[start:end if end != -1 else None])
