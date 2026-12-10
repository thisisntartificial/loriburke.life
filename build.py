#!/usr/bin/env python3
"""
Build script for the Lori Burke Rahm memorial site.

All editable content lives in content.json. Run this script after any edit:

    python3 build.py

It regenerates index.html, robots.txt, and sitemap.xml. No third-party
packages are required. The site is plain static HTML, CSS, and JavaScript.

To add photos, see the "photos" list in content.json and README.md.
"""

from __future__ import annotations

import html
import json
import shutil
from datetime import datetime, timedelta
from pathlib import Path
from urllib.parse import urlencode

ROOT = Path(__file__).resolve().parent
DIST = ROOT / "dist"
CONTENT = json.loads((ROOT / "content.json").read_text(encoding="utf-8"))


def e(value: str) -> str:
    """Escape text for HTML while preserving every character of the content."""
    return html.escape(value, quote=True)


def join_names(names: list[str]) -> str:
    if len(names) == 1:
        return names[0]
    if len(names) == 2:
        return f"{names[0]} and {names[1]}"
    return ", ".join(names[:-1]) + f", and {names[-1]}"


def external(url: str, text: str, class_name: str = "") -> str:
    cls = f' class="{class_name}"' if class_name else ""
    return (
        f'<a{cls} href="{e(url)}" target="_blank" rel="noopener">'
        f"{e(text)}<span class=\"sr-only\"> (opens in a new tab)</span></a>"
    )


def calendar_url(services: dict) -> str:
    """Return a Google Calendar link when a date is present, otherwise ''."""
    date_iso = services.get("dateISO", "").strip()
    if not date_iso:
        return ""
    start = datetime.fromisoformat(date_iso)
    if "T" in date_iso:
        end = start + timedelta(minutes=int(services.get("durationMinutes", 90)))
        dates = f"{start:%Y%m%dT%H%M%S}/{end:%Y%m%dT%H%M%S}"
        params = {"dates": dates, "ctz": "America/New_York"}
    else:
        end = start + timedelta(days=1)
        dates = f"{start:%Y%m%d}/{end:%Y%m%d}"
        params = {"dates": dates}

    location_parts = [services.get("location", "")]
    location_parts += services.get("addressLines", [])
    params.update(
        {
            "action": "TEMPLATE",
            "text": "Lori Burke Rahm — Services",
            "details": services.get("invitation", ""),
            "location": ", ".join(p for p in location_parts if p),
        }
    )
    return "https://calendar.google.com/calendar/render?" + urlencode(params)


# --------------------------------------------------------------------------
# Page fragments
# --------------------------------------------------------------------------

nav = CONTENT["nav"]
label_for = {item["href"].lstrip("#"): item["label"] for item in nav}

nav_items = "\n".join(
    f'          <li><a href="{e(item["href"])}">{e(item["label"])}</a></li>'
    for item in nav
)

hero = CONTENT["person"]
hero_photo = hero["heroPhoto"]

obit = CONTENT["obituary"]
obit_body = "\n".join(
    f'        <p>{e(paragraph)}</p>' for paragraph in obit[2:-2]
)
arrangements = obit[-1].split("\n")
arrangement_lines = "<br>\n          ".join(e(line) for line in arrangements)

family = CONTENT["family"]
survived_rows = "\n".join(
    f"""            <div class="relation-row">
              <dt>{e(group["label"])}</dt>
              <dd>{e(join_names(group["names"]))}</dd>
            </div>"""
    for group in family["survivedBy"]
)
niece_items = "\n".join(f"              <li>{e(name)}</li>" for name in family["niecesAndNephews"])
great_items = "\n".join(
    f"              <li>{e(name)}</li>" for name in family["greatNiecesAndNephews"]
)

wave_icon = (
    '<svg class="wave-icon" viewBox="0 0 44 16" aria-hidden="true" focusable="false">'
    '<path d="M2 10c6-8 12-8 18 0s12 8 18 0" fill="none" stroke="currentColor" '
    'stroke-width="1.6" stroke-linecap="round"/></svg>'
)

loved_cards = "\n".join(
    f"""          <li class="loved-card">
            {wave_icon}
            <h3>{e(title)}</h3>
          </li>"""
    for title in CONTENT["loved"]
)

services = CONTENT["services"]
cal_url = calendar_url(services)
has_service_details = bool(services.get("dateDisplay") or services.get("timeDisplay") or services.get("addressLines"))

if has_service_details:
    detail_rows = []
    if services.get("dateDisplay"):
        detail_rows.append(("Date", e(services["dateDisplay"])))
    if services.get("timeDisplay"):
        detail_rows.append(("Time", e(services["timeDisplay"])))
    if services.get("addressLines"):
        detail_rows.append(
            ("Location", e(services.get("location", "")) + "<br>" + "<br>".join(e(line) for line in services["addressLines"]))
        )
    service_details = "\n".join(
        f"""            <div class="service-row">
              <dt>{label}</dt>
              <dd>{value}</dd>
            </div>"""
        for label, value in detail_rows
    )
    service_actions = ""
    if cal_url:
        service_actions += (
            f'            <a class="button" href="{e(cal_url)}" target="_blank" rel="noopener">'
            'Add to calendar<span class="sr-only"> (opens in a new tab)</span></a>\n'
        )
    if services.get("mapUrl"):
        service_actions += (
            f'            <a class="button button--quiet" href="{e(services["mapUrl"])}" target="_blank" rel="noopener">'
            'Map<span class="sr-only"> (opens in a new tab)</span></a>\n'
        )
    service_block = f"""          <p class="service-invite">{e(services["invitation"])}</p>
          <dl class="service-details">
{service_details}
          </dl>
          <div class="service-actions">
{service_actions}          </div>"""
else:
    service_block = (
        f'          <p class="service-invite">{e(services["invitation"])} '
        f'<strong class="service-pending">{e(services["pendingNote"])}</strong></p>'
    )

memory = CONTENT["memory"]
charity_cards = []
for index, charity in enumerate(memory["charities"], start=1):
    charity_cards.append(
        f"""          <article class="charity-card">
            <h3>{external(charity["url"], charity["name"])}</h3>
            <div class="venmo">
              <span class="venmo-label">Venmo</span>
              <span class="venmo-handle" id="venmo-{index}">{e(charity["venmo"])}</span>
              <button class="copy-button" type="button" data-copy="{e(charity["venmo"])}" aria-describedby="venmo-{index}">Copy</button>
            </div>
          </article>"""
    )
charity_cards = "\n".join(charity_cards)

photo_album = CONTENT.get("photoAlbum", {})
album_photos = photo_album.get("photos", [])
album_groups: dict[str, list[dict]] = {}
for photo in album_photos:
    album_groups.setdefault(photo["year"], []).append(photo)
album_years = list(album_groups.keys())
default_year = photo_album.get("defaultYear") or (album_years[0] if album_years else "")
if default_year not in album_groups and album_years:
    default_year = album_years[0]
initial_count = int(photo_album.get("initialCount", 12))
page_size = int(photo_album.get("pageSize", 24))
total_photos = len(album_photos)


def photo_tile(photo: dict, index: int) -> str:
    """One print-framed thumbnail linking to its own Google Photos page."""
    number = index + 1
    alt = f"Photograph {number} from {photo['year']}"
    return f"""              <li class="photo-item">
                <a class="photo-link" href="{e(photo['href'])}" target="_blank" rel="noopener" aria-label="Open photograph {number} from {e(photo['year'])} in Google Photos (opens in a new tab)">
                  <span class="photo-frame">
                    <img src="{e(photo['thumb'])}" alt="{e(alt)}" width="{photo['w']}" height="{photo['h']}" loading="lazy" decoding="async" referrerpolicy="no-referrer">
                  </span>
                  <span class="photo-meta">
                    <span class="photo-number" aria-hidden="true">{number:02d}</span>
                    <span class="photo-open" aria-hidden="true">Open <span class="photo-arrow">↗</span></span>
                  </span>
                  <span class="sr-only"> (opens in a new tab)</span>
                </a>
              </li>"""


year_tabs = "\n".join(
    f"""            <button class="year-tab" type="button" data-year="{e(year)}" aria-label="Show {len(album_groups[year])} photograph{'s' if len(album_groups[year]) != 1 else ''} from {e(year)}" aria-pressed="{'true' if year == default_year else 'false'}" aria-controls="photo-wall-grid">
              <span class="year-number">{e(year)}</span>
              <span class="year-count">{len(album_groups[year])}</span>
            </button>"""
    for year in album_years
)

initial_photos = album_groups.get(default_year, [])[:initial_count]
initial_total = len(album_groups.get(default_year, []))
initial_tiles = "\n".join(photo_tile(photo, index) for index, photo in enumerate(initial_photos))
initial_shown = len(initial_photos)
initial_status = (
    f"The photograph from {default_year} is shown."
    if initial_total == 1
    else f"Showing {initial_shown} of {initial_total} photographs from {default_year}."
)
remaining = max(0, initial_total - initial_shown)
more_remaining = min(page_size, remaining)
more_label = (
    f"Show {more_remaining} more photograph{'s' if more_remaining != 1 else ''}"
    if remaining
    else "Show more photographs"
)
more_button = (
    f'              <button class="button button--quiet photo-more" type="button" data-photo-more aria-controls="photo-wall-grid">{e(more_label)}</button>'
    if remaining
    else ""
)

album_label = photo_album.get(
    "label", "View all {count} photographs in Google Photos"
).format(count=total_photos)
album_link = ""
if photo_album.get("url"):
    album_link = (
        f'              <a class="album-inline-link" href="{e(photo_album["url"])}" target="_blank" rel="noopener">'
        f'{e(album_label)}'
        '<span class="sr-only"> (opens in a new tab)</span></a>'
    )

photo_wall = ""
if album_photos:
    photo_wall = f"""        <div class="photo-wall" data-photo-wall data-initial-count="{initial_count}" data-page-size="{page_size}" data-year="{e(default_year)}" data-total="{initial_total}" aria-busy="false">
          <p class="photo-status" id="photo-status" role="status" aria-live="polite">{e(initial_status)}</p>
          <ul class="photo-wall-grid" id="photo-wall-grid" aria-label="Photographs from {e(default_year)}">
{initial_tiles}
          </ul>
          <div class="photo-wall-actions">
{more_button}
{album_link}
          </div>
        </div>"""

if album_photos:
    photos_section_inner = f"""        <h2 id="photos-title">{e(label_for["photos"])}</h2>
        <p class="year-label" id="year-label">Browse by year</p>
        <div class="year-tabs" role="group" aria-labelledby="year-label">
{year_tabs}
        </div>
{photo_wall}"""
else:
    photos_section_inner = f"""        <h2 id="photos-title">{e(label_for["photos"])}</h2>
        <div class="album-card">
          <a class="album-link" href="{e(photo_album.get("url", ""))}" target="_blank" rel="noopener">
            <span class="album-text">
              <span class="album-title">View the photo album</span>
              <span class="album-note">Opens in Google Photos<span class="sr-only"> (opens in a new tab)</span></span>
            </span>
            <span class="album-arrow" aria-hidden="true">&rarr;</span>
          </a>
        </div>"""

lightbox = ""

condolences = CONTENT["condolences"]
condolence_html = e(condolences["text"]).replace(
    e(condolences["linkText"]),
    external(condolences["url"], condolences["linkText"]),
    1,
)

page = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{e(CONTENT["site"]["title"])}</title>
  <meta name="description" content="{e(CONTENT["site"]["description"])}">
  <meta name="robots" content="index, follow">
  <meta name="theme-color" content="{e(CONTENT["site"]["themeColor"])}">
  <link rel="canonical" href="{e(CONTENT["site"]["url"])}/">

  <meta property="og:type" content="website">
  <meta property="og:site_name" content="{e(hero["name"])}">
  <meta property="og:title" content="{e(CONTENT["site"]["title"])}">
  <meta property="og:description" content="{e(CONTENT["site"]["description"])}">
  <meta property="og:url" content="{e(CONTENT["site"]["url"])}/">
  <meta property="og:image" content="{e(CONTENT["site"]["url"])}/assets/img/share-card.jpg">
  <meta property="og:image:type" content="image/jpeg">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="og:image:alt" content="{e(hero["name"])}, {e(hero["dates"])}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{e(CONTENT["site"]["title"])}">
  <meta name="twitter:description" content="{e(CONTENT["site"]["description"])}">
  <meta name="twitter:image" content="{e(CONTENT["site"]["url"])}/assets/img/share-card.jpg">
  <meta name="twitter:image:alt" content="{e(hero["name"])}, {e(hero["dates"])}">

  <link rel="icon" href="assets/img/favicon.svg" type="image/svg+xml">
  <link rel="preload" href="assets/fonts/lora-500-latin.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="preload" href="assets/fonts/atkinson-hyperlegible-400-latin.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="assets/css/fonts.css">
  <link rel="stylesheet" href="assets/css/styles.css">
  <script>document.documentElement.classList.add("js");</script>
</head>
<body id="top">
  <a class="skip-link" href="#main">Skip to content</a>

  <header class="site-header">
    <div class="header-inner">
      <a class="monogram" href="#top" aria-label="{e(hero["name"])} — back to top">LR</a>
      <nav class="site-nav" aria-label="Sections">
        <ul>
{nav_items}
        </ul>
      </nav>
    </div>
  </header>

  <main id="main">
    <section class="hero" aria-labelledby="hero-name">
      <div class="wrap hero-inner">
        <div class="hero-text">
          <h1 id="hero-name">{e(hero["name"])}</h1>
          <p class="hero-dates">{e(hero["dates"])}</p>
          <p class="hero-tagline">{e(hero["tagline"])}</p>
        </div>
        <figure class="hero-photo">
          <picture>
            <source type="image/webp" srcset="{e(hero_photo["webpSrcset"])}" sizes="(min-width: 900px) 38vw, 84vw">
            <img src="{e(hero_photo["jpg"])}" srcset="{e(hero_photo["jpgSrcset"])}" sizes="(min-width: 900px) 38vw, 84vw" alt="{e(hero_photo["alt"])}" width="{hero_photo["width"]}" height="{hero_photo["height"]}" fetchpriority="high" decoding="async">
          </picture>
        </figure>
      </div>
      <div class="hero-wave" aria-hidden="true">
        <svg viewBox="0 0 1440 60" preserveAspectRatio="none" focusable="false">
          <path d="M0 38c180-30 360-30 540 0s360 30 540 0 240-18 360-6" fill="none" stroke="currentColor" stroke-width="1.5"/>
          <path d="M0 48c180-30 360-30 540 0s360 30 540 0 240-18 360-6" fill="none" stroke="currentColor" stroke-width="1" opacity=".45"/>
        </svg>
      </div>
    </section>

    <section class="section" id="obituary" aria-labelledby="obituary-title">
      <div class="wrap">
        <h2 id="obituary-title">{e(label_for["obituary"])}</h2>
        <div class="obituary">
          <p class="obit-name">{e(obit[0])}</p>
          <p class="obit-dates">{e(obit[1])}</p>
          <div class="obit-rule" aria-hidden="true"></div>
{obit_body}
          <p class="obit-arrangements">{e(obit[-2])}</p>
          <p class="obit-home">
          {arrangement_lines}
          </p>
        </div>
      </div>
    </section>

    <section class="section section--sand" id="family" aria-labelledby="family-title">
      <div class="wrap">
        <h2 id="family-title">{e(label_for["family"])}</h2>
        <div class="family-grid">
          <div class="family-card family-card--wide">
            <h3>Survived by</h3>
            <dl class="relation-list">
{survived_rows}
            </dl>
          </div>
          <div class="family-card">
            <h3>Nieces and nephews</h3>
            <ul class="name-list name-list--two">
{niece_items}
            </ul>
          </div>
          <div class="family-card">
            <h3>Great-nieces and great-nephews</h3>
            <ul class="name-list name-list--two">
{great_items}
            </ul>
          </div>
          <div class="family-card family-card--wide">
            <h3>Predeceased by</h3>
            <p class="family-note">{e(family["predeceasedBy"])}</p>
          </div>
        </div>
      </div>
    </section>

    <section class="section" id="loved" aria-labelledby="loved-title">
      <div class="wrap">
        <h2 id="loved-title">{e(label_for["loved"])}</h2>
        <ul class="loved-grid">
{loved_cards}
        </ul>
      </div>
    </section>

    <section class="section section--sand" id="services" aria-labelledby="services-title">
      <div class="wrap">
        <h2 id="services-title">{e(label_for["services"])}</h2>
        <div class="service-card">
{service_block}
        </div>
      </div>
    </section>

    <section class="section" id="memory" aria-labelledby="memory-title">
      <div class="wrap">
        <h2 id="memory-title">{e(label_for["memory"])}</h2>
        <p class="memory-intro">{e(memory["intro"])}</p>
        <div class="charity-grid">
{charity_cards}
        </div>
        <p class="copy-status" role="status" aria-live="polite"></p>
      </div>
    </section>

    <section class="section section--sand" id="photos" aria-labelledby="photos-title">
      <div class="wrap">
{photos_section_inner}
      </div>
    </section>

    <section class="condolences" aria-labelledby="condolences-title">
      <div class="wrap">
        <h2 id="condolences-title">Condolences and Arrangements</h2>
        <p class="condolence-text">{condolence_html}</p>
        <div class="funeral-home">
          <p class="funeral-name">{external(condolences["funeralHomeUrl"], condolences["funeralHome"])}</p>
          <p>{e(condolences["location"])}<br>
          <a class="phone" href="{e(condolences["phoneHref"])}">{e(condolences["phoneDisplay"])}</a></p>
        </div>
      </div>
    </section>
  </main>

  <footer class="site-footer">
    <div class="wrap">
      <p class="footer-name">{e(hero["name"])}</p>
      <p class="footer-dates">{e(hero["dates"])}</p>
    </div>
  </footer>
{lightbox}
  <script src="assets/js/main.js" defer></script>
</body>
</html>
"""

if DIST.exists():
    shutil.rmtree(DIST)
DIST.mkdir(parents=True)
shutil.copytree(ROOT / "assets", DIST / "assets")
if (ROOT / "_headers").exists():
    shutil.copy2(ROOT / "_headers", DIST / "_headers")

(DIST / "assets" / "data").mkdir(parents=True, exist_ok=True)
(DIST / "assets" / "data" / "album.json").write_text(
    json.dumps({"photos": album_photos}, ensure_ascii=False, separators=(",", ":")),
    encoding="utf-8",
)

(DIST / "index.html").write_text(page, encoding="utf-8")

(DIST / "robots.txt").write_text(
    "User-agent: *\nAllow: /\n\nSitemap: %s/sitemap.xml\n" % CONTENT["site"]["url"],
    encoding="utf-8",
)
(DIST / "sitemap.xml").write_text(
    '<?xml version="1.0" encoding="UTF-8"?>\n'
    '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    "  <url>\n"
    f"    <loc>{e(CONTENT['site']['url'])}/</loc>\n"
    "  </url>\n"
    "</urlset>\n",
    encoding="utf-8",
)

print(f"Built dist/index.html ({len(page):,} bytes) from content.json")
