"""Public CV: a responsive web view and two parallel A4 layouts."""

from html import escape as esc

from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_ROW_HEIGHT_RULE
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Paragraph


def web(cv):
    email = esc(cv["email"])
    html = f'<h1>Kyle Smith</h1><address>IT professional · <a href="mailto:{email}">{email}</a></address><p>{esc(cv["summary"])}</p><h2>Experience</h2>'
    for job in cv["jobs"]:
        html += f"<article><h3>{esc(job['role'])}<span>{esc(job['dates'])}</span></h3><strong>{esc(job['employer'])}</strong>"
        for key in ["duties", "achievements"]:
            if key not in job:
                continue
            if key == "achievements":
                html += "<h4>Selected achievements</h4>"
            html += (
                "<ul>" + "".join(f"<li>{esc(line)}</li>" for line in job[key]) + "</ul>"
            )
        html += "</article>"
    html += '<h2>Education and selected training</h2><ul id="education">'
    for date, title, provider in cv["education"]:
        note = f"<br>{esc(provider)}" if provider else ""
        html += f"<li><time>{esc(date)}</time><div><strong>{esc(title)}</strong>{note}</div></li>"
    return html + "</ul><h2>Awards</h2><p>" + esc(cv["award"]) + "</p>"


def rows(cv):
    yield "section", "Executive summary", ""
    yield "text", cv["summary"], ""
    yield "section", "Skills summary", ""
    for key, value in cv["skills"].items():
        yield "skill", value, key + ": "
    yield "section", "Education, qualifications & awards", ""
    for date, title, provider in cv["education"]:
        yield "bullet", date + "  " + title + (" - " + provider if provider else ""), ""
    yield "bullet", cv["award"], ""
    yield "section", "Employment history", ""
    for i, j in enumerate(cv["jobs"]):
        if i == 1:
            yield "break", "", ""
        yield "org", j["employer"], j["dates"]
        yield "role", j["role"], ""
        for key, title in [
            ("duties", "Key duties:"),
            ("achievements", "Selected achievements:"),
        ]:
            if key in j:
                yield "label", title, ""
                for item in j[key]:
                    yield "bullet", item, ""
        if "summary" in j:
            yield "summary", j["summary"], "Summary: "
    yield "section", "Referees", ""
    yield "text", "Available on request.", ""


def element(parent, tag, **attrs):
    node = OxmlElement("w:" + tag)
    for key, value in attrs.items():
        node.set(qn("w:" + key), value)
    parent.append(node)
    return node


def run(p, text, size, bold=False, color="000000", italic=False):
    f = p.add_run(text).font
    f.name = "Arial"
    f.size = Pt(size)
    f.bold = bold
    f.italic = italic
    f.color.rgb = RGBColor.from_string(color)


def downloads(cv, out):
    width, height = A4
    margin = 39.5
    usable = width - 2 * margin
    pdf = Canvas(str(out / "Kyle-Smith-Resume.pdf"), pagesize=A4)
    pdf.setAuthor(cv["name"])
    pdf.setTitle(cv["name"] + " | CV")
    doc = Document()
    doc.core_properties.author = cv["name"]
    doc.core_properties.comments = ""
    sec = doc.sections[0]
    sec.page_width = Pt(width)
    sec.page_height = Pt(height)
    sec.top_margin = sec.left_margin = sec.right_margin = Pt(0)
    sec.bottom_margin = Pt(24)
    contact = "   |   ".join(["IT professional", cv["email"], cv["website"]])
    pdf.setFillColor("#333333")
    pdf.rect(0, height - 127, width, 127, fill=1, stroke=0)
    pdf.setFillColor("#ffffff")
    table = doc.add_table(rows=2, cols=1)
    table.autofit = False
    table.columns[0].width = Pt(width)
    for i, (text, size, baseline, ht) in enumerate(
        [(cv["name"], 20, 50, 81), (contact, 9, 94, 46)]
    ):
        pdf.setFont("Helvetica-Bold" if not i else "Helvetica", size)
        pdf.drawCentredString(width / 2, height - baseline, text)
        row = table.rows[i]
        row.height = Pt(ht)
        row.height_rule = WD_ROW_HEIGHT_RULE.EXACTLY
        cell = row.cells[0]
        cell.width = Pt(width)
        cell.vertical_alignment = (
            WD_CELL_VERTICAL_ALIGNMENT.CENTER
            if not i
            else WD_CELL_VERTICAL_ALIGNMENT.TOP
        )
        element(cell._tc.get_or_add_tcPr(), "shd", fill="333333")
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(0 if not i else 3)
        p.paragraph_format.space_after = Pt(0)
        run(p, text, size, not i, "FFFFFF")
    y = height - 151
    for tag, text, detail in rows(cv):
        if tag == "break":
            pdf.showPage()
            y = height - 30
            spacer = doc.add_paragraph()
            spacer.paragraph_format.page_break_before = True
            spacer.paragraph_format.line_spacing = Pt(30)
            spacer.paragraph_format.space_after = Pt(0)
            run(spacer, " ", 9)
            continue
        section = tag == "section"
        org = tag == "org"
        bullet = tag == "bullet"
        size = 12.5 if section else 11 if org else 10
        leading = size + 2.6
        bold = tag in ["org", "section", "role", "label"]
        gap = {
            "section": 10,
            "org": 9,
            "role": 2,
            "label": 4,
            "summary": 9,
            "skill": 1.4,
            "bullet": 3,
            "text": 2,
        }.get(tag, 0)
        color = "333333" if section or org else "444444" if tag == "role" else "000000"
        if section:
            text = text.upper()
        left = 48 if bullet else 10 if tag == "skill" else 0
        hanging = 18 if bullet else 10 if tag == "skill" else 0
        p = doc.add_paragraph()
        fmt = p.paragraph_format
        fmt.space_before = Pt(gap + (24 if y == height - 151 else 0))
        fmt.space_after = Pt(4 if section else 0)
        fmt.line_spacing = Pt(leading)
        fmt.left_indent = Pt(margin + left)
        fmt.right_indent = Pt(margin)
        fmt.first_line_indent = Pt(-hanging)
        fmt.keep_with_next = bold
        y -= gap
        if section:
            border = element(p._p.get_or_add_pPr(), "pBdr")
            element(border, "bottom", val="single", sz="6", space="1", color="333333")
        if bullet:
            fmt.tab_stops.add_tab_stop(Pt(margin + left))
            run(p, "•\t", 10)
            pdf.setFillColor("#000000")
            pdf.circle(margin + left - hanging + 1, y - 6, 1.55, fill=1, stroke=0)
        if org:
            fmt.tab_stops.add_tab_stop(Pt(width - margin), WD_TAB_ALIGNMENT.RIGHT)
            run(p, text, size, True, color)
            run(p, "\t" + detail, 10, True, "666666", True)
            pdf.setFont("Helvetica-Bold", size)
            pdf.setFillColor("#333333")
            pdf.drawString(margin, y - size, text)
            pdf.setFont("Helvetica-BoldOblique", 10)
            pdf.setFillColor("#666666")
            pdf.drawRightString(width - margin, y - size, detail)
            assert (
                pdf.stringWidth(text, "Helvetica-Bold", size)
                + pdf.stringWidth(detail, "Helvetica-BoldOblique", 10)
                < usable - 4
            )
            y -= leading
        else:
            if detail:
                run(p, detail, 10, True)
            run(p, text, size, bold, color)
            style = ParagraphStyle(
                tag,
                fontSize=size,
                leading=leading,
                fontName="Helvetica-Bold" if bold else "Helvetica",
                textColor="#" + color,
                firstLineIndent=-10 if tag == "skill" else 0,
            )
            line = Paragraph(
                ("<b>" + esc(detail) + "</b>" if detail else "") + esc(text), style
            )
            y -= line.wrap(usable - left, height)[1]
            line.drawOn(pdf, margin + left, y)
        if section:
            pdf.setStrokeColor("#333333")
            pdf.setLineWidth(0.8)
            pdf.line(margin, y, width - margin, y)
            y -= 4
        if y < 24:
            raise ValueError("CV overflow: rebalance the two pages")
    pdf.save()
    doc.save(out / "Kyle-Smith-Resume.docx")
