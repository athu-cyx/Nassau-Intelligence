from xml.sax.saxutils import escape

from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    Image,
    PageBreak,
    KeepTogether,
)


NAVY = "#172033"
BLUE = "#315BA8"
GRAY = "#64748B"


def add_page_field(paragraph):
    field = OxmlElement("w:fldSimple")
    field.set(qn("w:instr"), "PAGE")
    paragraph._p.append(field)


def write_docx(pages, path):
    document = Document()

    section = document.sections[0]
    section.page_width = Inches(8.27)
    section.page_height = Inches(11.69)
    section.top_margin = Inches(0.72)
    section.bottom_margin = Inches(0.72)
    section.left_margin = Inches(0.75)
    section.right_margin = Inches(0.75)

    normal = document.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(10.5)
    normal.paragraph_format.space_after = Pt(8)
    normal.paragraph_format.line_spacing = 1.12

    heading = document.styles["Heading 1"]
    heading.font.name = "Calibri"
    heading.font.size = Pt(23)
    heading.font.color.rgb = RGBColor.from_string("172033")
    heading.paragraph_format.space_after = Pt(14)

    header = section.header.paragraphs[0]
    run = header.add_run("NASSAU INTELLIGENCE  /  UNIFIED MENTOR")
    run.bold = True
    run.font.size = Pt(9)
    run.font.color.rgb = RGBColor.from_string("315BA8")

    footer = section.footer.paragraphs[0]
    footer.add_run("Financial Analytics  |  Page ")
    add_page_field(footer)

    document.core_properties.title = pages[0]["title"]
    document.core_properties.subject = "Financial profitability analysis"
    document.core_properties.author = "Nassau Intelligence"

    for index, page in enumerate(pages):
        if index:
            document.add_page_break()

        document.add_heading(page["title"], level=1)

        for kind, content in page["blocks"]:
            if kind == "paragraph":
                document.add_paragraph(content)

            elif kind == "table":
                grid = document.add_table(
                    rows=1,
                    cols=len(content[0]),
                )

                grid.style = "Table Grid"

                for row_index, row in enumerate(content):
                    cells = (
                        grid.rows[0].cells
                        if row_index == 0
                        else grid.add_row().cells
                    )

                    for cell, text in zip(cells, row):
                        cell.text = str(text)

                        if row_index == 0:
                            shading = OxmlElement("w:shd")
                            shading.set(qn("w:fill"), "172033")
                            cell._tc.get_or_add_tcPr().append(shading)

                        for paragraph in cell.paragraphs:
                            paragraph.paragraph_format.space_after = Pt(4)

                            for run in paragraph.runs:
                                run.font.size = Pt(9)
                                if row_index == 0:
                                    run.bold = True
                                    run.font.color.rgb = RGBColor(255,255,255)

                document.add_paragraph()

            elif kind == "figure":
                image_path, caption = content

                document.add_picture(
                    str(image_path),
                    width=Inches(6.55),
                )

                paragraph = document.add_paragraph(caption)
                paragraph.runs[0].italic = True
                paragraph.runs[0].font.size = Pt(9)

    document.save(path)

    reopened = Document(path)

    if len(reopened.paragraphs) == 0:
        raise RuntimeError("Word document verification failed.")

    return len(reopened.inline_shapes)


def write_pdf(pages, path):
    normal = ParagraphStyle(
        "Body",
        fontName="Helvetica",
        fontSize=10,
        leading=14,
        textColor=colors.HexColor(NAVY),
        spaceAfter=9,
        splitLongWords=True,
    )

    heading = ParagraphStyle(
        "Heading",
        fontName="Helvetica-Bold",
        fontSize=22,
        leading=27,
        spaceAfter=17,
        textColor=colors.HexColor(NAVY),
    )

    cell_style = ParagraphStyle(
        "Cell",
        parent=normal,
        fontSize=9,
        leading=12,
        spaceAfter=0,
    )

    header_style = ParagraphStyle(
        "TableHeader",
        parent=cell_style,
        fontName="Helvetica-Bold",
        textColor=colors.white,
    )

    caption_style = ParagraphStyle(
        "Caption",
        parent=normal,
        fontSize=9,
        leading=12,
        textColor=colors.HexColor(GRAY),
    )

    doc = SimpleDocTemplate(
        str(path),
        pagesize=A4,
        rightMargin=47,
        leftMargin=47,
        topMargin=61,
        bottomMargin=55,
        title=pages[0]["title"],
        author="Nassau Intelligence",
    )

    story = []

    for index, page in enumerate(pages):
        if index:
            story.append(PageBreak())

        story.append(
            Paragraph(escape(page["title"]), heading)
        )

        for kind, content in page["blocks"]:

            if kind == "paragraph":
                story.append(
                    Paragraph(escape(content), normal)
                )

            elif kind == "table":
                rows = [
                    [
                        Paragraph(
                            escape(str(value)),
                            header_style if row_index == 0 else cell_style,
                        )
                        for value in row
                    ]
                    for row_index, row in enumerate(content)
                ]

                columns = len(content[0])

                fractions = {
                    2: [0.42, 0.58],
                    3: [0.48, 0.26, 0.26],
                    4: [0.40, 0.20, 0.22, 0.18],
                }.get(columns, [1 / columns] * columns)

                grid = Table(
                    rows,
                    colWidths=[doc.width * value for value in fractions],
                    repeatRows=1,
                    hAlign="LEFT",
                )

                grid.setStyle(TableStyle([
                    ("BACKGROUND", (0,0), (-1,0), colors.HexColor(NAVY)),
                    ("ROWBACKGROUNDS", (0,1), (-1,-1), [
                        colors.white,
                        colors.HexColor("#F1F5F9"),
                    ]),
                    ("GRID", (0,0), (-1,-1), 0.35, colors.HexColor("#CBD5E1")),
                    ("VALIGN", (0,0), (-1,-1), "TOP"),
                    ("LEFTPADDING", (0,0), (-1,-1), 8),
                    ("RIGHTPADDING", (0,0), (-1,-1), 8),
                    ("TOPPADDING", (0,0), (-1,-1), 7),
                    ("BOTTOMPADDING", (0,0), (-1,-1), 7),
                ]))

                story.extend([grid, Spacer(1, 12)])

            elif kind == "figure":
                image_path, caption = content

                width = doc.width
                height = width * 560 / 1400

                story.append(
                    KeepTogether([
                        Image(
                            str(image_path),
                            width=width,
                            height=height,
                        ),
                        Paragraph(escape(caption), caption_style),
                    ])
                )

    def decorate(canvas, document):
        width, height = A4

        canvas.setStrokeColor(colors.HexColor("#CBD5E1"))
        canvas.line(47, height - 44, width - 47, height - 44)

        canvas.setFont("Helvetica-Bold", 9)
        canvas.setFillColor(colors.HexColor(BLUE))
        canvas.drawString(
            47,
            height - 33,
            "NASSAU INTELLIGENCE  /  UNIFIED MENTOR",
        )

        canvas.line(47, 42, width - 47, 42)
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(colors.HexColor(GRAY))
        canvas.drawString(47, 28, "Historical financial analysis")

        canvas.drawRightString(
            width - 47,
            28,
            f"Page {document.page}",
        )

    doc.build(
        story,
        onFirstPage=decorate,
        onLaterPages=decorate,
    )

    if not path.read_bytes().startswith(b"%PDF"):
        raise RuntimeError("PDF verification failed.")

    return doc.page