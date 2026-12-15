from pathlib import Path
import re

navigation = """<nav>
                <a href="{{ url_for('index') }}">Главная</a>
                <a href="{{ url_for('quests') }}">Квесты</a>
                <a href="{{ url_for('bookings') }}">Бронирования</a>
                <a href="{{ url_for('schedule') }}">Расписание</a>
            </nav>"""

files = [
    "index.html",
    "quests.html",
    "bookings.html",
    "schedule.html"
]

for filename in files:
    path = Path("app/templates") / filename

    if not path.exists():
        print(f"Не найден: {filename}")
        continue

    content = path.read_text(encoding="utf-8")
    updated, count = re.subn(
        r"<nav>.*?</nav>",
        navigation,
        content,
        count=1,
        flags=re.DOTALL
    )

    if count:
        path.write_text(updated, encoding="utf-8")
        print(f"Исправлено: {filename}")
    else:
        print(f"Блок навигации не найден: {filename}")

print("Готово!")
