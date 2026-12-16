from docx import Document
from docx.oxml.ns import qn
from pathlib import Path

path = Path("docs/Итоговый_отчет_учебная_практика.docx")
doc = Document(path)

print("=" * 65)
print("DOCX FORMATTING INSPECTION")
print("=" * 65)

for i, section in enumerate(doc.sections, 1):
    print(f"\n--- SECTION {i} ---")
    print("Page width:", round(section.page_width.cm, 2), "cm")
    print("Page height:", round(section.page_height.cm, 2), "cm")
    print("Top margin:", round(section.top_margin.cm, 2), "cm")
    print("Bottom margin:", round(section.bottom_margin.cm, 2), "cm")
    print("Left margin:", round(section.left_margin.cm, 2), "cm")
    print("Right margin:", round(section.right_margin.cm, 2), "cm")
    print("Header distance:", round(section.header_distance.cm, 2), "cm")
    print("Footer distance:", round(section.footer_distance.cm, 2), "cm")
    print("Different first page:", section.different_first_page_header_footer)

    print("Header text:", repr(" | ".join(p.text for p in section.header.paragraphs)))
    print("Footer text:", repr(" | ".join(p.text for p in section.footer.paragraphs)))

    footer_xml = section.footer._element.xml
    print("Footer PAGE field:", "PAGE" in footer_xml)
    print("Footer NUMPAGES field:", "NUMPAGES" in footer_xml)

print("\n--- NORMAL STYLE ---")
normal = doc.styles["Normal"]
print("Font:", normal.font.name)
print("Font size:", normal.font.size.pt if normal.font.size else None)
print("Bold:", normal.font.bold)
print("Alignment:", normal.paragraph_format.alignment)
print("First line indent:", normal.paragraph_format.first_line_indent.cm if normal.paragraph_format.first_line_indent else None)
print("Left indent:", normal.paragraph_format.left_indent.cm if normal.paragraph_format.left_indent else None)
print("Line spacing:", normal.paragraph_format.line_spacing)
print("Space before:", normal.paragraph_format.space_before.pt if normal.paragraph_format.space_before else 0)
print("Space after:", normal.paragraph_format.space_after.pt if normal.paragraph_format.space_after else 0)

print("\n--- FONT DISTRIBUTION ---")
fonts = {}
sizes = {}
for p in doc.paragraphs:
    for run in p.runs:
        if run.text.strip():
            font = run.font.name or "(style/default)"
            size = run.font.size.pt if run.font.size else "(style/default)"
            fonts[font] = fonts.get(font, 0) + len(run.text)
            sizes[size] = sizes.get(size, 0) + len(run.text)

print("Fonts:", fonts)
print("Sizes:", sizes)

print("\n--- PARAGRAPH SAMPLES ---")
for i, p in enumerate(doc.paragraphs):
    if p.text.strip() and (
        p.style.name.startswith("Heading")
        or p.text.strip() in ("АННОТАЦИЯ", "ABSTRACT", "ВВЕДЕНИЕ", "ЗАКЛЮЧЕНИЕ", "СПИСОК ИСТОЧНИКОВ")
    ):
        fmt = p.paragraph_format
        print(
            f"[{i}] style={p.style.name!r}; "
            f"align={fmt.alignment}; "
            f"keep_with_next={fmt.keep_with_next}; "
            f"page_break_before={fmt.page_break_before}; "
            f"text={p.text[:100]!r}"
        )

print("\n--- TABLES ---")
print("Tables:", len(doc.tables))
print("First table rows/columns:",
      (len(doc.tables[0].rows), len(doc.tables[0].columns)) if doc.tables else None)

print("\n--- DOCUMENT FIELDS ---")
xml = doc._element.xml
print("TOC field:", "TOC" in xml)
print("PAGE field anywhere:", "PAGE" in xml)
print("NUMPAGES field anywhere:", "NUMPAGES" in xml)

print("\n========== INSPECTION COMPLETE ==========")
