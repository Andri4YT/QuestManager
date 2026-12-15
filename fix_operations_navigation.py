from pathlib import Path

root = Path(__file__).resolve().parent
templates = root / "app" / "templates"

files = ["index.html", "quests.html", "bookings.html", "schedule.html"]

link = """<a href="{{ url_for('operations') }}">Проведение квестов</a>"""

for filename in files:
    path = templates / filename
    source = path.read_text(encoding="utf-8-sig")

    if "url_for('operations')" in source:
        print(f"{filename}: ссылка уже есть.")
        continue

    marker = """<a href="{{ url_for('schedule') }}">"""
    position = source.find(marker)

    if position == -1:
        print(f"{filename}: не найден пункт расписания, файл пропущен.")
        continue

    end = source.find("</a>", position) + len("</a>")
    source = source[:end] + "\n                " + link + source[end:]

    path.write_text(source, encoding="utf-8")
    print(f"{filename}: ссылка добавлена.")

