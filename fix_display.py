from pathlib import Path
import re

app_path = Path("app.py")
source = app_path.read_text(encoding="utf-8-sig")

if "from datetime import datetime" not in source:
    source = source.replace(
        "import sqlite3",
        "import sqlite3\nfrom datetime import datetime",
        1
    )

filter_code = '''

@app.template_filter("datetimeformat")
def datetimeformat(value):
    if not value:
        return ""
    return datetime.fromisoformat(value).strftime("%d.%m.%Y %H:%M")

'''

if 'def datetimeformat(value):' not in source:
    source = source.replace(
        "\ndef get_db():",
        filter_code + "\ndef get_db():",
        1
    )

app_path.write_text(source, encoding="utf-8")

for filename in ("index.html", "quests.html", "bookings.html"):
    path = Path("app/templates") / filename

    if not path.exists():
        continue

    html = path.read_text(encoding="utf-8-sig")
    html = re.sub(
        r"\{\{\s*(\w+)\.start_at\s*\}\}",
        r"{{ \1.start_at|datetimeformat }}",
        html
    )
    path.write_text(html, encoding="utf-8")

print("Форматирование дат добавлено.")
