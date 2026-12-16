from docx import Document
from docx.oxml.ns import qn
from pathlib import Path

doc = Document(Path("docs/Итоговый_отчет_учебная_практика.docx"))

print("========== СТИЛИ ЗАГОЛОВКОВ ==========")
for name in ("Heading 1", "Heading 2", "Heading 3"):
    style = doc.styles[name]
    pf = style.paragraph_format
    print(f"\n{name}")
    print("Font:", style.font.name)
    print("Size:", style.font.size.pt if style.font.size else None)
    print("Bold:", style.font.bold)
    print("Alignment:", pf.alignment)
    print("Keep with next:", pf.keep_with_next)
    print("Page break before:", pf.page_break_before)
    print("Space before:", pf.space_before.pt if pf.space_before else 0)
    print("Space after:", pf.space_after.pt if pf.space_after else 0)

print("\n========== ФОРМАТИРОВАНИЕ ТАБЛИЦ ==========")
for i, table in enumerate(doc.tables, 1):
    if i > 5:
        break
    print(f"\nTable {i}: {len(table.rows)} rows x {len(table.columns)} columns")
    print("Style:", table.style.name if table.style else None)
    for row in table.rows[:2]:
        print(" | ".join(cell.text[:65].replace("\n", " ") for cell in row.cells))
        for cell in row.cells:
            for p in cell.paragraphs:
                for run in p.runs:
                    if run.text.strip():
                        print(
                            "  Run:",
                            repr(run.text[:35]),
                            "font=", run.font.name,
                            "size=", run.font.size.pt if run.font.size else None,
                            "bold=", run.bold
                        )
                        break
                else:
                    continue
                break

print("\n========== КОЛОНТИТУЛ ==========")
for i, section in enumerate(doc.sections, 1):
    for j, p in enumerate(section.footer.paragraphs):
        print(f"Section {i}, footer paragraph {j}")
        print("Text:", repr(p.text))
        print("Alignment:", p.alignment)
        print("XML:", p._p.xml[:2500])

print("\n========== ГОТОВО ==========")
