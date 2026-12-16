from docx import Document
from docx.shared import Cm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn


# ============================================================
# ОБЩИЕ ПАРАМЕТРЫ ДОКУМЕНТА
# ============================================================

FONT_NAME = "Times New Roman"
FONT_SIZE = 14
LINE_SPACING = 1.5
FIRST_LINE_INDENT = 1.25

PAGE_MARGIN_LEFT = 3.0
PAGE_MARGIN_RIGHT = 1.5
PAGE_MARGIN_TOP = 2.0
PAGE_MARGIN_BOTTOM = 2.0

DOCUMENT_TITLE = "ОТЧЁТ ПО УЧЕБНОЙ ПРАКТИКЕ"


# ============================================================
# НАСТРОЙКА ШРИФТА
# ============================================================

def set_run_font(run, size=FONT_SIZE, bold=False, italic=False):
    run.font.name = FONT_NAME
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic

    run._element.rPr.rFonts.set(qn("w:eastAsia"), FONT_NAME)
    run._element.rPr.rFonts.set(qn("w:cs"), FONT_NAME)

    return run


# ============================================================
# НАСТРОЙКА АБЗАЦА
# ============================================================

def format_paragraph(
    paragraph,
    alignment=WD_ALIGN_PARAGRAPH.JUSTIFY,
    first_line=True,
    space_before=0,
    space_after=0
):
    paragraph.alignment = alignment

    paragraph.paragraph_format.line_spacing = LINE_SPACING
    paragraph.paragraph_format.space_before = Pt(space_before)
    paragraph.paragraph_format.space_after = Pt(space_after)

    if first_line:
        paragraph.paragraph_format.first_line_indent = Cm(
            FIRST_LINE_INDENT
        )
    else:
        paragraph.paragraph_format.first_line_indent = Cm(0)

    paragraph.paragraph_format.widow_control = True

    return paragraph


# ============================================================
# СОЗДАНИЕ ДОКУМЕНТА
# ============================================================

def create_document():
    doc = Document()

    section = doc.sections[0]

    section.page_width = Cm(21)
    section.page_height = Cm(29.7)

    section.left_margin = Cm(PAGE_MARGIN_LEFT)
    section.right_margin = Cm(PAGE_MARGIN_RIGHT)
    section.top_margin = Cm(PAGE_MARGIN_TOP)
    section.bottom_margin = Cm(PAGE_MARGIN_BOTTOM)

    styles = doc.styles

    normal = styles["Normal"]
    normal.font.name = FONT_NAME
    normal.font.size = Pt(FONT_SIZE)
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), FONT_NAME)
    normal._element.rPr.rFonts.set(qn("w:cs"), FONT_NAME)

    normal.paragraph_format.line_spacing = LINE_SPACING
    normal.paragraph_format.space_after = Pt(0)
    normal.paragraph_format.first_line_indent = Cm(FIRST_LINE_INDENT)

    # Заголовки разделов
    for style_name in ["Heading 1", "Heading 2", "Heading 3"]:
        style = styles[style_name]
        style.font.name = FONT_NAME
        style.font.color.rgb = RGBColor(0, 0, 0)
        style._element.rPr.rFonts.set(qn("w:eastAsia"), FONT_NAME)
        style._element.rPr.rFonts.set(qn("w:cs"), FONT_NAME)
        style.paragraph_format.keep_with_next = True
        style.paragraph_format.first_line_indent = Cm(0)

    styles["Heading 1"].font.size = Pt(14)
    styles["Heading 1"].font.bold = True
    styles["Heading 1"].paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    styles["Heading 1"].paragraph_format.space_before = Pt(12)
    styles["Heading 1"].paragraph_format.space_after = Pt(12)

    styles["Heading 2"].font.size = Pt(14)
    styles["Heading 2"].font.bold = True
    styles["Heading 2"].paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
    styles["Heading 2"].paragraph_format.space_before = Pt(10)
    styles["Heading 2"].paragraph_format.space_after = Pt(6)

    styles["Heading 3"].font.size = Pt(14)
    styles["Heading 3"].font.bold = True
    styles["Heading 3"].paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT

    # Нижний колонтитул с номером страницы
    footer = section.footer
    footer_paragraph = footer.paragraphs[0]
    footer_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER

    run = footer_paragraph.add_run()
    set_run_font(run, size=12)

    field = OxmlElement("w:fldSimple")
    field.set(qn("w:instr"), "PAGE")
    run._r.addnext(field)

    return doc


# ============================================================
# ДОБАВЛЕНИЕ ТЕКСТОВОГО АБЗАЦА
# ============================================================

def add_text(doc, text, bold=False, italic=False, alignment=None):
    paragraph = doc.add_paragraph()

    if alignment is None:
        alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    format_paragraph(
        paragraph,
        alignment=alignment,
        first_line=(alignment == WD_ALIGN_PARAGRAPH.JUSTIFY)
    )

    run = paragraph.add_run(text)
    set_run_font(run, bold=bold, italic=italic)

    return paragraph


# ============================================================
# ДОБАВЛЕНИЕ ЗАГОЛОВКА
# ============================================================

def add_heading(doc, text, level=1):
    paragraph = doc.add_paragraph(style=f"Heading {level}")
    paragraph.paragraph_format.first_line_indent = Cm(0)

    run = paragraph.add_run(text)
    set_run_font(run, size=14, bold=True)

    return paragraph


# ============================================================
# ДОБАВЛЕНИЕ ПОДПИСИ К РИСУНКУ
# ============================================================

def add_figure_caption(doc, text):
    paragraph = doc.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.paragraph_format.first_line_indent = Cm(0)
    paragraph.paragraph_format.keep_with_next = False

    run = paragraph.add_run(text)
    set_run_font(run, size=12)

    return paragraph


# ============================================================
# ДОБАВЛЕНИЕ ИЗОБРАЖЕНИЯ
# ============================================================

def add_picture(doc, image_path, width=15):
    paragraph = doc.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.paragraph_format.first_line_indent = Cm(0)

    run = paragraph.add_run()
    run.add_picture(image_path, width=Cm(width))

    return paragraph


# ============================================================
# ДОБАВЛЕНИЕ ТАБЛИЦЫ
# ============================================================

def set_cell_shading(cell, fill="D9E2F3"):
    shading = OxmlElement("w:shd")
    shading.set(qn("w:fill"), fill)
    cell._tc.get_or_add_tcPr().append(shading)


def add_table(doc, headers, rows):
    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"

    for index, header in enumerate(headers):
        cell = table.rows[0].cells[index]
        cell.text = str(header)
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        set_cell_shading(cell)

    for row_data in rows:
        cells = table.add_row().cells

        for index, value in enumerate(row_data):
            cells[index].text = str(value)
            cells[index].vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER

    for row_index, row in enumerate(table.rows):
        for cell in row.cells:
            for paragraph in cell.paragraphs:
                paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
                paragraph.paragraph_format.first_line_indent = Cm(0)
                paragraph.paragraph_format.line_spacing = 1.0

                for run in paragraph.runs:
                    set_run_font(
                        run,
                        size=12,
                        bold=(row_index == 0)
                    )

    return table


# ============================================================
# РАЗРЫВ СТРАНИЦЫ
# ============================================================

def add_page_break(doc):
    doc.add_page_break()


# ============================================================
# ПРОВЕРКА НАСТРОЕК
# ============================================================

def get_document_settings():
    return {
        "font": FONT_NAME,
        "font_size": FONT_SIZE,
        "line_spacing": LINE_SPACING,
        "first_line_indent_cm": FIRST_LINE_INDENT,
        "margins_cm": {
            "left": PAGE_MARGIN_LEFT,
            "right": PAGE_MARGIN_RIGHT,
            "top": PAGE_MARGIN_TOP,
            "bottom": PAGE_MARGIN_BOTTOM
        }
    }
