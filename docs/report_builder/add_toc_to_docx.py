from pathlib import Path
from shutil import copy2
from zipfile import ZipFile
from docx import Document
from docx.shared import Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.text.paragraph import Paragraph

DOCS = Path("docs")
INTRO = "\u0412\u0412\u0415\u0414\u0415\u041d\u0418\u0415"
TOC_TITLE = "\u0421\u041e\u0414\u0415\u0420\u0416\u0410\u041d\u0418\u0415"

# Находим единственный итоговый DOCX.
files = [
    p for p in DOCS.glob("*.docx")
    if "backup" not in p.name.lower()
    and "before_toc" not in p.name.lower()
    and not p.name.startswith("~$")
]

if len(files) != 1:
    raise RuntimeError(
        f"Expected exactly one report DOCX, found {len(files)}: "
        + ", ".join(p.name for p in files)
    )

path = files[0]
print("[INFO] Report:", path.name)

# Проверяем, что оглавление ещё не добавлено.
doc = Document(path)

existing_fields = [
    node.text or ""
    for node in doc.element.body.xpath(".//w:instrText")
]

if any("TOC" in value for value in existing_fields):
    raise RuntimeError("TOC field already exists. No changes made.")

# Находим заголовок введения.
matches = [
    p for p in doc.paragraphs
    if p.text.strip().upper() == INTRO
]

if len(matches) != 1:
    raise RuntimeError(
        f"Expected one INTRODUCTION heading, found {len(matches)}"
    )

heading = matches[0]
print("[OK] Introduction heading found.")

# Создаём резервную копию.
backup = path.with_name(path.stem + "_before_toc" + path.suffix)

if not backup.exists():
    copy2(path, backup)

print("[OK] Backup:", backup.name)

# Создаём XML-абзац для заголовка оглавления.
title_xml = OxmlElement("w:p")
title_paragraph = Paragraph(title_xml, heading._parent)
title_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
title_paragraph.paragraph_format.first_line_indent = 0
title_paragraph.paragraph_format.space_before = Pt(0)
title_paragraph.paragraph_format.space_after = Pt(18)

title_run = title_paragraph.add_run(TOC_TITLE)
title_run.bold = True
title_run.font.name = "Times New Roman"
title_run.font.size = Pt(14)

# Создаём абзац с настоящим полем Word TOC.
toc_xml = OxmlElement("w:p")
toc_paragraph = Paragraph(toc_xml, heading._parent)
toc_paragraph.paragraph_format.first_line_indent = 0

def add_field_char(paragraph, field_type):
    run = paragraph.add_run()
    element = OxmlElement("w:fldChar")
    element.set(qn("w:fldCharType"), field_type)
    run._r.append(element)

add_field_char(toc_paragraph, "begin")

run = toc_paragraph.add_run()
instruction = OxmlElement("w:instrText")
instruction.set(qn("xml:space"), "preserve")
instruction.text = ' TOC \\o "1-2" \\h \\z \\u '
run._r.append(instruction)

add_field_char(toc_paragraph, "separate")

placeholder = toc_paragraph.add_run(
    "Open in Word and update the table of contents."
)
placeholder.font.name = "Times New Roman"
placeholder.font.size = Pt(12)

add_field_char(toc_paragraph, "end")

# Разрыв страницы после оглавления — перед введением.
break_xml = OxmlElement("w:p")
break_paragraph = Paragraph(break_xml, heading._parent)
break_paragraph.add_run().add_break(WD_BREAK.PAGE)

# Вставляем элементы перед введением в правильном порядке.
for element in reversed([
    title_paragraph._p,
    toc_paragraph._p,
    break_paragraph._p,
]):
    heading._p.addprevious(element)

# Просим Word обновить поля при открытии документа.
settings = doc.settings.element
update_fields = settings.find(qn("w:updateFields"))

if update_fields is None:
    update_fields = OxmlElement("w:updateFields")
    settings.append(update_fields)

update_fields.set(qn("w:val"), "true")

# Сохраняем.
doc.save(path)
print("[OK] DOCX saved.")

# Проверяем сохранённый файл непосредственно внутри архива DOCX.
with ZipFile(path) as archive:
    xml = archive.read("word/document.xml").decode("utf-8")
    settings_xml = archive.read("word/settings.xml").decode("utf-8")

checks = {
    "Contents title": TOC_TITLE in xml,
    "TOC field": "TOC" in xml,
    "Heading levels 1-2": 'TOC \\\\o "1-2"' in xml,
    "Field begin": 'w:fldCharType="begin"' in xml,
    "Field separate": 'w:fldCharType="separate"' in xml,
    "Field end": 'w:fldCharType="end"' in xml,
    "Automatic update": "w:updateFields" in settings_xml,
}

print("\n========== FINAL TOC CHECK ==========")
for name, result in checks.items():
    print(f"{name}: {'OK' if result else 'FAILED'}")

if not all(checks.values()):
    raise RuntimeError("TOC verification failed.")

print("\n[SUCCESS] Automatic table of contents inserted.")
print("[SUCCESS] Report:", path.resolve())
print("[SUCCESS] Backup:", backup.resolve())
