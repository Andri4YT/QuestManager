import sys
import shutil
from pathlib import Path
from datetime import datetime

PROJECT_DIR = Path(__file__).resolve().parents[2]
BUILDER_DIR = Path(__file__).resolve().parent
DOCS_DIR = PROJECT_DIR / "docs"

sys.path.insert(0, str(BUILDER_DIR))

from config import create_document

from part_1_intro import build_part as build_part_1
from part_2_research import build_part as build_part_2
from part_3_design import build_part as build_part_3
from part_4_implementation import build_part as build_part_4
from part_5_java import build_part as build_part_5
from part_6_testing import build_part as build_part_6
from part_7_organization import build_part as build_part_7
from part_8_foreign_source import build_part as build_part_8
from part_9_conclusion import build_part as build_part_9


OUTPUT_FILE = DOCS_DIR / "Итоговый_отчет_учебная_практика.docx"
BACKUP_FILE = DOCS_DIR / "Итоговый_отчет_учебная_практика_backup.docx"





def add_reference_citations(doc):
    """Adds bibliography citations to relevant paragraphs."""

    citation_rules = [
        ("\u0430\u043d\u0433\u043b\u043e\u044f\u0437\u044b\u0447\u043d\u0430\u044f \u043d\u0430\u0443\u0447\u043d\u0430\u044f \u043f\u0443\u0431\u043b\u0438\u043a\u0430\u0446\u0438\u044f Oppenheimer J.", " [4]"),
        ("\u0432\u043a\u043b\u044e\u0447\u0430\u044f \u0424\u0435\u0434\u0435\u0440\u0430\u043b\u044c\u043d\u044b\u0439 \u0437\u0430\u043a\u043e\u043d \u2116 152-\u0424\u0417", " [3]"),
        ("Python, Flask \u0438 SQLite. Python \u043f\u0440\u0438\u043c\u0435\u043d\u044f\u043b\u0441\u044f", " [5], [6], [7]"),
        ("\u043e\u0441\u043d\u043e\u0432\u043d\u044b\u0435 \u0441\u0443\u0449\u043d\u043e\u0441\u0442\u0438 \u043f\u0440\u0435\u0434\u043c\u0435\u0442\u043d\u043e\u0439 \u043e\u0431\u043b\u0430\u0441\u0442\u0438 \u0431\u044b\u043b\u0438 \u0434\u043e\u043f\u043e\u043b\u043d\u0438\u0442\u0435\u043b\u044c\u043d\u043e \u0440\u0435\u0430\u043b\u0438\u0437\u043e\u0432\u0430\u043d\u044b", " [8]"),
        ("\u0414\u043b\u044f \u0445\u0440\u0430\u043d\u0435\u043d\u0438\u044f \u0438\u0441\u0442\u043e\u0440\u0438\u0438 \u0438\u0437\u043c\u0435\u043d\u0435\u043d\u0438\u0439 \u043f\u0440\u043e\u0435\u043a\u0442\u0430 \u043f\u0440\u0438\u043c\u0435\u043d\u044f\u043b\u0430\u0441\u044c \u0441\u0438\u0441\u0442\u0435\u043c\u0430 \u043a\u043e\u043d\u0442\u0440\u043e\u043b\u044f \u0432\u0435\u0440\u0441\u0438\u0439 Git", " [9]"),
        ("\u0442\u0435\u043a\u0441\u0442\u043e\u0432\u044b\u0435 \u043e\u043f\u0438\u0441\u0430\u043d\u0438\u044f, \u0441\u0445\u0435\u043c\u044b \u0430\u043b\u0433\u043e\u0440\u0438\u0442\u043c\u043e\u0432 \u0438 \u0434\u0438\u0430\u0433\u0440\u0430\u043c\u043c\u044b \u0431\u0438\u0437\u043d\u0435\u0441-\u043f\u0440\u043e\u0446\u0435\u0441\u0441\u043e\u0432", " [10]"),
    ]

    added = []
    found = []

    for paragraph in doc.paragraphs:
        paragraph_text = paragraph.text.strip()

        for fragment, citation in citation_rules:
            if fragment.lower() in paragraph_text.lower():
                found.append(citation.strip())
                if citation.strip() not in paragraph_text:
                    paragraph.add_run(citation)
                    added.append(citation.strip())
                break

    for index, paragraph in enumerate(doc.paragraphs):
        if paragraph.text.strip().startswith("6.5."):
            if index + 1 < len(doc.paragraphs):
                target = doc.paragraphs[index + 1]
                if "[1], [2]" not in target.text:
                    target.add_run(" [1], [2]")
                    added.append("[1], [2] -> section 6.5")
                else:
                    found.append("[1], [2] -> section 6.5")
            break

    print("\n========== CITATIONS ==========")
    print("Found rules:", ", ".join(found) if found else "none")
    for citation in added:
        print(f"[OK] Added {citation}")
    print(f"Total citations added: {len(added)}")


def main():
    print("=" * 65)
    print("СБОРКА ИТОГОВОГО ОТЧЁТА ПО УЧЕБНОЙ ПРАКТИКЕ")
    print("=" * 65)

    DOCS_DIR.mkdir(parents=True, exist_ok=True)

    if OUTPUT_FILE.exists() and not BACKUP_FILE.exists():
        shutil.copy2(OUTPUT_FILE, BACKUP_FILE)
        print(f"[OK] Резервная копия создана: {BACKUP_FILE.name}")
    elif BACKUP_FILE.exists():
        print(f"[INFO] Резервная копия уже существует: {BACKUP_FILE.name}")

    doc = create_document()

    parts = [
        ("Аннотация, Abstract и введение", build_part_1),
        ("Исследование предметной области", build_part_2),
        ("Проектирование системы", build_part_3),
        ("Реализация на Python", build_part_4),
        ("Объектно-ориентированная реализация на Java", build_part_5),
        ("Тестирование и отладка", build_part_6),
        ("Организационное обеспечение", build_part_7),
        ("Перевод и глоссарий", build_part_8),
        ("Заключение и список источников", build_part_9),
    ]

    for number, (name, build_function) in enumerate(parts, start=1):
        print(f"\n[{number}/{len(parts)}] {name}...")
        build_function(doc)
        print("[OK] Раздел добавлен")

    doc.core_properties.title = "Отчёт по учебной практике"
    doc.core_properties.subject = (
        "Разработка системы автоматизации управления квестами QuestManager"
    )
    doc.core_properties.keywords = (
        "учебная практика, QuestManager, Python, Java, Flask, SQLite"
    )

    add_reference_citations(doc)

    doc.save(OUTPUT_FILE)

    print("\n" + "=" * 65)
    print("СБОРКА ЗАВЕРШЕНА")
    print("=" * 65)
    print(f"Файл: {OUTPUT_FILE}")
    print(f"Размер: {OUTPUT_FILE.stat().st_size:,} байт")
    print(f"Абзацев: {len(doc.paragraphs)}")
    print(f"Таблиц: {len(doc.tables)}")
    print(f"Изображений: {len(doc.inline_shapes)}")
    print(f"Резервная копия: {BACKUP_FILE.exists()}")


if __name__ == "__main__":
    main()
