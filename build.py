"""Build only approved public content. No credentials needed."""

import hashlib
import json
import re
import shutil
import urllib.request
from html import escape
from http.client import HTTPException
from pathlib import Path
from xml.sax.saxutils import escape as xml

import markdown
import yaml
from docx import Document
from docx.shared import Mm, Pt, RGBColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph, SimpleDocTemplate

out = Path("dist")
content = Path("content")
profile = "https://github.com/AxiteYT"
back = '<a class="back" href="/">← Home</a>'


def page(route, title, body):
    html = f"""<!doctype html><html lang="en-AU"><head>
 <meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
 <title>{escape(title)}</title><link rel="canonical" href="https://kylesmith.au/{route}">
 <link rel="stylesheet" href="/style.css"></head>{body}</html>"""
    target = out / ((route or "index") + ".html")
    target.parent.mkdir(exist_ok=True, parents=True)
    target.write_text(html)


def projects():
    groups = yaml.safe_load((content / "projects.yaml").read_text())
    curated = {key for group in groups.values() for key in group}
    discovered = []
    try:
        for i in range(1, 21):
            with urllib.request.urlopen(
                f"https://api.github.com/users/AxiteYT/repos?type=owner&per_page=100&page={i}",
                timeout=8,
            ) as response:
                data = response.read(4000001)
                if len(data) > 4000000:
                    raise ValueError("oversize response")
                batch = json.loads(data)
                if not isinstance(batch, list):
                    raise TypeError("invalid repositories")
                for r in batch:
                    if not isinstance(r, dict):
                        raise TypeError("invalid entry")
                    name = r.get("name")
                    if (
                        r.get("private") is False
                        and r.get("visibility") == "public"
                        and isinstance(name, str)
                        and re.fullmatch(r"[a-zA-Z0-9_][a-zA-Z0-9._-]*", name)
                        and name not in curated
                    ):
                        discovered.append(r)
                if len(batch) < 100:
                    break
    except (OSError, ValueError, HTTPException, TypeError):
        print("GitHub unavailable; using curated project list")
        discovered = []
    for r in discovered:
        key = "Forks" if r.get("fork") else "Other repositories"
        groups.setdefault(key, {})[r["name"]] = str(
            r.get("description") or "View the repository on GitHub."
        )[:400]
    body = f'<header>{back}<a href="{profile}"><img alt="" src="/github.png">GitHub</a></header><h1>Projects</h1>'
    for group, items in groups.items():
        body += f"<section><h2>{escape(group)}</h2>"
        for name, summary in items.items():
            assert re.fullmatch(r"[a-zA-Z0-9_][a-zA-Z0-9._-]*", name)
            body += f'<article><h3><a href="{profile}/{name}">{name} <span aria-hidden="true">↗</span></a></h3><p>{escape(summary)}</p></article>'
        body += "</section>"
    page(
        "projects",
        "Projects — Kyle Smith",
        f'<body><main class="list">{body}<footer>{back}</footer></main></body>',
    )


def resume():
    source = (content / "resume.yaml").read_bytes()
    version = hashlib.sha256(source).hexdigest()[:12]
    doc = Document()
    doc.core_properties.author = "Kyle Smith"
    doc.core_properties.comments = ""
    sec = doc.sections[0]
    sec.page_width = Mm(210)
    sec.page_height = Mm(297)
    sec.top_margin = sec.bottom_margin = sec.left_margin = sec.right_margin = Mm(15)
    styles = {
        "h1": (28, 0),
        "address": (11, 2),
        "p": (11, 5),
        "h2": (16, 10),
        "h3": (12, 7),
    }
    blocks = []
    html = back
    for row in yaml.safe_load(source):
        ((tag, t),) = row.items()
        size, gap = styles[tag]
        bold = tag.startswith("h")
        color = "563590" if tag in ("address", "h2") else "171722"
        p = doc.add_paragraph()
        fmt = p.paragraph_format
        fmt.space_before = Pt(gap)
        fmt.space_after = Pt(0)
        fmt.line_spacing = 1.0
        fmt.keep_with_next = bold
        font = p.add_run(t).font
        font.name = "Calibri"
        font.size = Pt(size)
        font.bold = bold
        font.color.rgb = RGBColor.from_string(color)
        style = ParagraphStyle(
            tag,
            fontName="Helvetica-Bold" if bold else "Helvetica",
            fontSize=size,
            leading=size * 1.25,
            spaceBefore=gap,
            textColor="#" + color,
            keepWithNext=bold,
        )
        blocks.append(Paragraph(xml(t), style))
        text = escape(t)
        if tag == "address":
            role, email, _ = text.split("  |  ")
            text = f'{role} · <a href="mailto:{email}">{email}</a>'
        if tag == "h3" and "  |  " in text:
            text = text.replace("  |  ", "<span>") + "</span>"
        html += f"<{tag}>{text}</{tag}>"
    doc.save(out / "Kyle-Smith-Resume.docx")
    SimpleDocTemplate(
        str(out / "Kyle-Smith-Resume.pdf"),
        pagesize=A4,
        title="Kyle Smith | Résumé",
        author="Kyle Smith",
        leftMargin=40,
        rightMargin=40,
        topMargin=39,
        bottomMargin=39,
    ).build(blocks)
    html += f'<footer><a class="btn" download href="/Kyle-Smith-Resume.pdf?v={version}">Download PDF ↓</a><a download href="/Kyle-Smith-Resume.docx?v={version}">Download Word (.docx) ↓</a></footer>'
    page(
        "resume", "Kyle Smith — Résumé", f'<body class="cv"><main>{html}</main></body>'
    )


def home():
    posts = ""
    for file in sorted((content / "blog").glob("*.md"), reverse=True):
        assert re.fullmatch("[a-z0-9-]+", file.stem)
        first, _, body = file.read_text().partition("\n")
        assert first.startswith("# ")
        title = first[2:].strip()
        route = "blog/" + file.stem
        page(
            route,
            title,
            f'<body class="cv"><main class="post">{back}<h1>{escape(title)}</h1>{markdown.markdown(body, extensions=["fenced_code"])}</main></body>',
        )
        posts += f'<p><a href="/{route}">{escape(title)}</a></p>'
    template = Path("src/home.html").read_text()
    if posts:
        page(
            "blog",
            "Writing — Kyle Smith",
            f'<body class="cv"><main>{back}<h1>Writing</h1>{posts}</main></body>',
        )
        template = template.replace("<nav ", '<a href="/blog">Writing →</a><nav ', 1)
    page(
        "",
        "Kyle Smith — IT professional",
        template.replace(
            "ABOUT_SLOT",
            "<h2>About me</h2>" + markdown.markdown((content / "about.md").read_text()),
        ),
    )


if __name__ == "__main__":
    if out.exists():
        shutil.rmtree(out)
    out.mkdir()
    for path in [
        "public/instagram.webp",
        "public/github.png",
        "public/youtube.webp",
        "public/_headers",
        "src/style.css",
        "src/waves.js",
    ]:
        shutil.copyfile(path, out / Path(path).name)
    home()
    resume()
    projects()
    (out / "404.html").write_text(
        '<!doctype html><title>Not found</title><a href="/">Return home</a>'
    )
