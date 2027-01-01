import runpy
from pathlib import Path

import yaml
from bs4 import BeautifulSoup
from docx import Document
from pypdf import PdfReader

runpy.run_path("check_seo.py")
out = Path("dist")
assert (out / "index.html").is_file(), "missing generated homepage"


def page(name):
    return BeautifulSoup((out / name).read_text(), "html.parser")


home = page("index.html")
assert home.select_one(".bio") and home.select_one(
    'a[href="https://github.com/AxiteYT"]'
)
assert home.select_one('a[href="/projects"]') and home.select_one('a[href="/resume"]')
projects = page("projects.html").select("article a")
assert len(projects) == len({a["href"] for a in projects}) > 0
for f in out.rglob("*.html"):
    soup = page(f.relative_to(out))
    for node in soup.select("[href], [src]"):
        url = node.get("href", node.get("src")).split("?")[0].split("#")[0]
        if not url or url.startswith(("https://", "mailto:")):
            continue
        assert url.startswith("/") and not url.startswith("//") and ".." not in url, (
            f,
            url,
        )
        path = out / (url.strip("/") or "index.html")
        assert path.is_file() or Path(str(path) + ".html").is_file(), (f, url)
cv = page("resume.html")
assert len(cv.select("footer a[download]")) == 2
pdf = PdfReader(out / "Kyle-Smith-Resume.pdf")
word = Document(out / "Kyle-Smith-Resume.docx")


assert len(pdf.pages) == 2
assert len(cv.select("#education li")) >= 4
for item in cv.select("#education li"):
    assert item.find("time") and item.find("strong")
assert word.tables and word.tables[0].cell(0, 0).text.strip().startswith(
    "Kyle Gary Smith"
)
for org in (
    "Office of Parliamentary Counsel",
    "Australian Centre for International Agricultural Research",
    "Australian Institute of Aboriginal and Torres Strait Islander Studies",
):
    assert org in cv.get_text() and org not in home.get_text()


def normal(t):
    return " ".join(t.split())


data = yaml.safe_load(Path("content/resume.yaml").read_text())
assert len(cv.select("#education li")) == len(data["education"])
words = " ".join(
    [cell.text for row in word.tables[0].rows for cell in row.cells]
    + [p.text for p in word.paragraphs]
)
for text in [cv.get_text(" "), " ".join(p.extract_text() for p in pdf.pages), words]:
    for job in data["jobs"]:
        for item in [
            job["employer"],
            job["role"],
            job["dates"],
            *job["duties"],
            *job.get("achievements", []),
        ]:
            assert normal(item) in normal(text), item
    for entry in data["education"]:
        for part in entry:
            assert normal(part) in normal(text), part
print("Verified navigation, résumé formats and", len(projects), "repository links")
