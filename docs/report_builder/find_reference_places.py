from pathlib import Path
from docx import Document

path = Path("docs/Итоговый_отчет_учебная_практика.docx")
doc = Document(path)

keywords = [
    "стандарт", "безопасност", "персональн", "152-ФЗ",
    "индустри", "рынок", "образовательн", "квест-комнат",
    "Python", "Flask", "SQLite", "Java", "Git", "Mermaid",
    "escape room", "команд", "обучен"
]

print("========== АБЗАЦЫ ДЛЯ РАССТАНОВКИ ССЫЛОК ==========")

for i, p in enumerate(doc.paragraphs):
    text = p.text.strip()
    if text and any(k.lower() in text.lower() for k in keywords):
        print(f"\n[{i}] {text}")

print("\n========== КОНЕЦ ==========")
