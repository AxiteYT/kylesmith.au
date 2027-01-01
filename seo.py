"""Metadata and crawler resources for production URLs, including new posts."""

import json
from html import escape
from textwrap import shorten

from bs4 import BeautifulSoup

ROOT = "https://kylesmith.au/"
DESCRIPTIONS = {
    "": "Kyle Smith is a Canberra IT professional working with infrastructure, automation and Linux. Explore his projects, résumé and public profiles.",
    "resume": "Kyle Smith’s experience in IT support, infrastructure and PowerShell automation, plus education and training. Download his résumé as PDF or Word.",
    "projects": "Explore Kyle Smith’s GitHub projects, including NixOS configurations, PowerShell tools and a Rust chat overlay for OBS.",
    "blog": "Technical notes and articles by Kyle Smith on IT, Linux and personal projects.",
}
PAGES = {}


def metadata(route, title, body):
    url = ROOT + route
    soup = BeautifulSoup(body, "html.parser")
    post = route.startswith("blog/")
    description = (
        DESCRIPTIONS.get(route)
        or shorten(
            title
            + " — "
            + " ".join(p.get_text(" ", strip=True) for p in soup.select("p")),
            width=160,
            placeholder="…",
        )
        or title
    )
    PAGES[route] = (title, description)
    person = {
        "@type": "Person",
        "@id": ROOT + "#kyle",
        "name": "Kyle Smith",
        "url": ROOT,
        "jobTitle": "IT professional",
    }
    if not route:
        person["sameAs"] = [a["href"] for a in soup.select('nav a[href^="https://"]')]
    kind = {
        "": "ProfilePage",
        "resume": "AboutPage",
        "projects": "CollectionPage",
        "blog": "Blog",
    }.get(route, "BlogPosting")
    schema = {
        "@context": "https://schema.org",
        "@type": kind,
        "url": url,
        "name": title,
        "description": description,
        "inLanguage": "en-AU",
        "image": ROOT + "share.png",
        "author": person,
    }
    if not route:
        schema["mainEntity"] = person
    if post:
        schema["headline"] = title
    tags = [f'<link rel="canonical" href="{url}">']
    for key, value in {
        "description": description,
        "author": "Kyle Smith",
        "og:locale": "en_AU",
        "og:site_name": "Kyle Smith",
        "og:title": title,
        "og:type": "article" if post else "website",
        "og:url": url,
        "og:description": description,
        "og:image": ROOT + "share.png",
        "og:image:alt": "Kyle Smith — IT professional, Canberra",
        "og:image:width": "1200",
        "og:image:height": "630",
        "twitter:card": "summary_large_image",
        "twitter:title": title,
        "twitter:description": description,
        "twitter:image": ROOT + "share.png",
    }.items():
        attr = "property" if key.startswith("og:") else "name"
        tags.append(f'<meta {attr}="{key}" content="{escape(value)}">')
    safe = json.dumps(schema, ensure_ascii=False).replace("<", r"\u003c")
    tags.append(f'<script type="application/ld+json">{safe}</script>')
    return "\n".join(tags)


def discovery_files(out):
    sitemap = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
    ]
    guide = ["# Kyle Smith", "", "> " + DESCRIPTIONS[""], "", "## Pages", ""]
    for route, (title, desc) in sorted(PAGES.items()):
        url = ROOT + route
        sitemap.append(f"  <url><loc>{escape(url)}</loc></url>")
        label = title.replace("[", "(").replace("]", ")")
        guide.append(f"- [{label}]({url}): {desc}")
    sitemap.append("</urlset>")
    (out / "sitemap.xml").write_text("\n".join(sitemap) + "\n")
    (out / "robots.txt").write_text(
        f"User-agent: *\nAllow: /\n\nSitemap: {ROOT}sitemap.xml\n"
    )
    for name in ("llms.txt", "llm.txt"):
        (out / name).write_text("\n".join(guide) + "\n")
