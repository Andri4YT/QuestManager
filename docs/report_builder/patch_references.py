from pathlib import Path

path = Path("docs/report_builder/build_report.py")
source = path.read_text(encoding="utf-8-sig")

function_code = '''

def add_reference_citations(doc):
    """Добавляет внутритекстовые ссылки к соответствующим абзацам."""
    citation_rules = [
        ("В дальнейшем квесты стали развиваться", " [1], [2]"),
        ("включая Федеральный закон № 152-ФЗ", " [3]"),
        ("публикация Oppenheimer J.", " [4]"),
        ("Python, Flask и SQLite. Python применялся", " [5], [6], [7]"),
        ("основные сущности предметной области были дополнительно реализованы", " [8]"),
        ("Для хранения истории изменений проекта применялась система контроля версий Git", " [9]"),
        ("текстовые описания, схемы алгоритмов и диаграммы бизнес-процессов", " [10]"),
    ]

    added = []

    for paragraph in doc.paragraphs:
        paragraph_text = paragraph.text.strip()

        for fragment, citation in citation_rules:
            if fragment.lower() in paragraph_text.lower():
                if citation.strip() not in paragraph_text:
                    paragraph.add_run(citation)
                    added.append(citation.strip())
                break

    print("\\n========== ВНУТРИТЕКСТОВЫЕ ССЫЛКИ ==========")
    for citation in added:
        print(f"[OK] Добавлена ссылка {citation}")

    print(f"Всего добавлено ссылок: {len(added)}")

'''

if "def add_reference_citations(doc):" not in source:
    marker = "\ndef main():"
    if marker not in source:
        raise RuntimeError("Не найдено место для добавления функции перед main().")
    source = source.replace(marker, function_code + marker, 1)

call = "    add_reference_citations(doc)\n"

if call.strip() not in source:
    marker = "    doc.save(OUTPUT_FILE)"
    if marker not in source:
        raise RuntimeError("Не найден вызов doc.save(OUTPUT_FILE).")
    source = source.replace(marker, call + marker, 1)

path.write_text(source, encoding="utf-8")
print("Сборщик обновлён:", path)
