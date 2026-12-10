#!/usr/bin/env python3
"""Verify the generated page against content.json: obituary, names, and metadata."""
import json
import re
from pathlib import Path

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parent
content = json.loads((ROOT / "content.json").read_text(encoding="utf-8"))
page = (ROOT / "dist" / "index.html").read_text(encoding="utf-8")
soup = BeautifulSoup(page, "html.parser")

obituary = soup.select_one(".obituary")
found = []
for p in obituary.find_all("p", recursive=True):
    text = p.get_text("\n", strip=True)
    text = "\n".join(re.sub(r"[ \t]+", " ", line) for line in text.split("\n"))
    found.append(text)

expected = content["obituary"]
print("Paragraphs found:", len(found))
for index, (actual, wanted) in enumerate(zip(found, expected), start=1):
    if actual != wanted:
        print(f"MISMATCH paragraph {index}:")
        print("  page:  ", repr(actual))
        print("  source:", repr(wanted))
if len(found) != len(expected):
    print(f"COUNT MISMATCH: page {len(found)} vs source {len(expected)}")
else:
    print("Obituary paragraph count matches:", len(expected))
    print("All paragraphs match verbatim:", all(a == b for a, b in zip(found, expected)))

# Family names must appear character-for-character.
family_text = page
missing = []
for group in content["family"]["survivedBy"]:
    for name in group["names"]:
        if name not in family_text:
            missing.append(name)
for name in content["family"]["niecesAndNephews"] + content["family"]["greatNiecesAndNephews"]:
    if name not in family_text:
        missing.append(name)
if content["family"]["predeceasedBy"] not in family_text:
    missing.append("Predeceased sentence")
print("Missing family names:", missing or "none")

# Metadata checks
checks = {
    "title": f'<title>{content["site"]["title"]}</title>',
    "description": f'content="{content["site"]["description"]}"',
    "canonical": f'rel="canonical" href="{content["site"]["url"]}/"',
    "og:title": f'property="og:title" content="{content["site"]["title"]}"',
    "og:image": f'property="og:image" content="{content["site"]["url"]}/assets/img/share-card.jpg"',
    "twitter:card": 'name="twitter:card" content="summary_large_image"',
    "robots": 'name="robots" content="index, follow"',
}
for label, needle in checks.items():
    print(f"Meta {label}:", "ok" if needle in page else "MISSING")

# All external links must open in a new tab.
links = re.findall(r'<a\s+[^>]*href="(https?://[^"]+)"[^>]*>', page)
for href in links:
    tag = re.search(r'<a[^>]*href="' + re.escape(href) + r'"[^>]*>', page).group(0)
    ok = 'target="_blank"' in tag and "noopener" in tag
    print("External link:", href, "ok" if ok else "MISSING target/rel")

print("Album link present:", "https://photos.app.goo.gl/s8nrkjM85LH6hMFb8" in page)
print("Venmo link check (must be none):", "venmo.com" in page.lower() or "venmo.me" in page.lower())
from PIL import Image
im = Image.open(ROOT / "dist/assets/img/share-card.jpg")
print("Share card size:", im.size)
