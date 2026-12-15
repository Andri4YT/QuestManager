from pathlib import Path

path = Path("app.py")
source = path.read_text(encoding="utf-8-sig")

source = source.replace(
    "app = Flask(__name__)",
    'app = Flask(__name__, template_folder="app/templates", static_folder="app/static")'
)

path.write_text(source, encoding="utf-8")

print("Настройки Flask исправлены.")
