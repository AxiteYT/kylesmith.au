import json
import xml.etree.ElementTree as ET
from pathlib import Path

from bs4 import BeautifulSoup

out = Path("dist")
root = "https://kylesmith.au/"
urls = set()
descriptions = set()
for path in out.rglob("*.html"):
    if path.name == "404.html":
        continue
    route = path.relative_to(out).with_suffix("").as_posix()
    url = root + ("" if route == "index" else route)
    page = BeautifulSoup(path.read_text(), "html.parser")
    assert page.select_one("link[rel=canonical]")["href"] == url
    assert page.select_one('meta[property="og:url"]')["content"] == url
    assert (
        page.select_one('meta[name="twitter:card"]')["content"] == "summary_large_image"
    )
    assert page.select_one('meta[property="og:image"]')["content"] == root + "share.png"
    desc = page.select_one("meta[name=description]")["content"]
    assert desc and desc not in descriptions
    descriptions.add(desc)
    assert (
        json.loads(page.select_one('script[type="application/ld+json"]').string)["url"]
        == url
    )
    urls.add(url)
assert (out / "share.png").stat().st_size > 0
assert urls == {
    n.text
    for n in ET.parse(out / "sitemap.xml").findall(
        ".//{http://www.sitemaps.org/schemas/sitemap/0.9}loc"
    )
}
assert "Sitemap: " + root + "sitemap.xml" in (out / "robots.txt").read_text()
index = (out / "llms.txt").read_text()
assert index == (out / "llm.txt").read_text() and all(
    "(" + url + ")" in index for url in urls
)
print("SEO checks passed:", len(urls), "pages")
