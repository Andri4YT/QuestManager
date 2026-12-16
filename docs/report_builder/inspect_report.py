from pathlib import Path
from docx import Document
import re

base = Path(__file__).resolve().parent.parent
docx_path = base / "Итоговый_отчет_учебная_практика.docx"
output_path = base / "report_extracted_text.txt"

doc = Document(docx_path)

lines = []
for paragraph in doc.paragraphs:
    text = paragraph.text.strip()
    if text:
        lines.append(text)

for table_index, table in enumerate(doc.tables, 1):
    lines.append(f"\n[ТАБЛИЦА {table_index}]")
    for row in table.rows:
        lines.append(" | ".join(cell.text.replace("\n", " / ").strip() for cell in row.cells))

full_text = "\n".join(lines)
output_path.write_text(full_text, encoding="utf-8")

print("=" * 65)
print("ПРОВЕРКА ИТОГОВОГО ОТЧЁТА")
print("=" * 65)

print(f"Файл: {docx_path.name}")
print(f"Размер: {docx_path.stat().st_size:,} байт")
print(f"Абзацев: {len(doc.paragraphs)}")
print(f"Таблиц: {len(doc.tables)}")
print(f"Встроенных изображений: {len(doc.inline_shapes)}")
print(f"Текст сохранён: {output_path}")

print("\n========== ЗАГОЛОВКИ ==========")
for p in doc.paragraphs:
    if p.style and p.style.name.startswith("Heading"):
        print(f"[{p.style.name}] {p.text}")

print("\n========== ПОИСК АРТЕФАКТОВ ==========")
patterns = {
    "Внутренние маркеры цитирования": r"cite|turn\d+(?:view|search|news)\d+",
    "Заглушка количества страниц": r"\bX\s*с\.",
    "Незаполненные шаблоны": r"\[ВСТАВИТЬ|\[УКАЗАТЬ|TODO|TBD|Lorem ipsum",
    "Возможные ошибки кодировки": r"Рџ|Р°|Рё|РІ|Рµ|Рє|Рѕ|РЅ|Рё|Рј|Р°",
}

for label, pattern in patterns.items():
    matches = list(re.finditer(pattern, full_text, flags=re.IGNORECASE))
    print(f"\n{label}: {len(matches)}")
    for match in matches[:10]:
        start = max(0, match.start() - 70)
        end = min(len(full_text), match.end() + 100)
        print("  ...", full_text[start:end].replace("\n", " "), "...")

print("\n========== ПОСЛЕДНИЕ 80 СТРОК ==========")
for line in lines[-80:]:
    print(line)

print("\n========== ПРОВЕРКА ЗАВЕРШЕНА ==========")
