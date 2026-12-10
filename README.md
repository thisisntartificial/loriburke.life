# Lori Burke Rahm memorial site

A static, single-page memorial site for Lori Burke Rahm at
**https://loriburke.life**.

The site is plain HTML, CSS, and JavaScript. There is no backend, database,
login, analytics, tracking, cookies, advertising, or donation widget.

## Live site and permanent hosting

- **Custom domain:** https://loriburke.life/ and https://www.loriburke.life/
- **Permanent host:** GitHub Pages
- **Repository:** https://github.com/thisisntartificial/loriburke.life
- **Source branch:** `main` (the editable project source)
- **Published branch:** `gh-pages` (the repository root is the website)
- **Custom-domain file:** `CNAME` contains `loriburke.life`; do not delete it.
- **`.nojekyll`:** present, so GitHub Pages serves the files exactly as built.

The site was published from the built `dist/` folder. The preview server used
during development is only a preview; the GitHub Pages copy is the permanent
site.

### DNS records

These are the records in Cloudflare for `loriburke.life`. All are **DNS only**
(grey cloud), TTL Auto, so GitHub Pages can issue its HTTPS certificate:

| Type | Name | Content |
|---|---|---|
| A | `@` | `185.199.108.153` |
| A | `@` | `185.199.109.153` |
| A | `@` | `185.199.110.153` |
| A | `@` | `185.199.111.153` |
| CNAME | `www` | `thisisntartificial.github.io` |

`www` redirects to the apex domain. GitHub Pages provisions the HTTPS
certificate automatically once the DNS records resolve. If GitHub asks for a
TXT verification record in the repository's **Settings → Pages** screen, add the
exact TXT record it shows.

### Publishing an update

1. Edit `content.json` (the single content file).
2. Rebuild:

   ```bash
   cd /home/ubuntu/loriburke-site
   python3 build.py
   python3 verify.py
   ```

3. Copy the rebuilt files over the publishing repository and push:

   ```bash
   cp -a /home/ubuntu/loriburke-site/dist/. /home/ubuntu/loriburke-pages/
   cd /home/ubuntu/loriburke-pages
   git add -A
   git commit -m "Update memorial site"
   git push origin gh-pages
   ```

GitHub Pages rebuilds automatically after the push. The `CNAME`, `.nojekyll`,
and `.github/` files in the publishing repository are not part of `dist/`; the
copy above leaves them in place.

## The one content file

Everything editable lives in **`content.json`**:

- the obituary text (verbatim),
- family groups and names,
- the "What She Loved" cards,
- service details and links,
- charity links and Venmo handles,
- the Google Photos album link and the 580-photo wall data,
- condolences and funeral-home details,
- site title, description, and canonical URL.

After any edit, rebuild the deployable site:

```bash
python3 build.py
```

This regenerates the **`dist/`** folder. `dist/` is the complete website.

Preview locally:

```bash
python3 build.py
python3 -m http.server 8000 --directory dist
```

Then open <http://localhost:8000>.

## Updating service details

The Services block currently shows:

> Relatives and friends are invited to attend her services at St. Mary's.
> Day, date, and time to be announced.

When the day, date, time, and address are known, fill in these fields in
`content.json` under `"services"`:

```json
"dateISO": "YYYY-MM-DDTHH:MM",
"dateDisplay": "Day, Month Date, Year",
"timeDisplay": "Time",
"addressLines": ["First line of address", "Second line of address"],
"mapUrl": "https://link-to-a-map",
"durationMinutes": 90
```

- `dateISO` drives the **Add to calendar** link. Use `YYYY-MM-DDTHH:MM` for a
  timed service, or `YYYY-MM-DD` for an all-day event.
- `dateDisplay` and `timeDisplay` are the words shown on the page.
- `addressLines` can be empty, one line, or several lines.
- `mapUrl` is optional. The Map button only appears when this is filled in.
- `durationMinutes` is used for the calendar event; 90 minutes is the default.

As soon as `dateDisplay` (or `timeDisplay` or `addressLines`) has a value, the
"to be announced" note is replaced by the details, the Add to calendar button,
and (if provided) the Map button. Until then, no map or address is shown.

## Photos

### The Google Photos album

The album is:

```json
"photoAlbum": {
  "url": "https://photos.app.goo.gl/s8nrkjM85LH6hMFb8",
  "label": "View all 580 photographs in Google Photos",
  "defaultYear": "2026",
  "initialCount": 12,
  "pageSize": 24,
  "photos": [ ... ]
}
```

The Photos section is a year-by-year photo wall:

- 16 year tabs, newest first, from 2026 back to 2009.
- 12 framed thumbnails initially, then **Show 24 more photographs**.
- Each thumbnail is a link to that individual photo's Google Photos page and
  opens in a new tab.
- **View all 580 photographs in Google Photos** opens the shared album in a new
  tab.
- The full photo list is loaded lazily from `dist/assets/data/album.json` only
  when the Photos section is near the viewport.
- Thumbnails are hotlinked from Google Photos at `=w600` with
  `referrerpolicy="no-referrer"`. No Google Photos images are downloaded or
  re-hosted by the site.

The 580 entries were read from the public album on December 9, 2026. If the
album changes, refresh the list in `content.json` (or replace
`photoAlbum.photos` with a freshly generated list) and rebuild. The thumbnail
URLs are Google-hosted; if Google changes them, the affected entries need to be
refreshed from the album.

### Local photos (optional)

The build still supports local photo entries in `content.json` under
`"photos"`:

```json
{
  "src": "assets/img/photo-1.jpg",
  "alt": "Description of the photo",
  "caption": "Optional caption"
}
```

`alt` is required for accessibility. Use photos around 1200 pixels wide and
compressed as JPEG or WebP. The current site uses the Google Photos wall above;
the local `"photos"` list is empty.

## Social share image

The share image used by Facebook, iMessage, and other apps is
`dist/assets/img/share-card.jpg`, exactly **1200 × 630** pixels. It is generated
from `share-card.html` using the group photo in `source-photos/`.

To regenerate it after changing the text or photo:

```bash
# Serve the project root (not dist), because share-card.html uses source-photos/
python3 -m http.server 8000
chromium --headless=new --no-sandbox --disable-gpu --hide-scrollbars \
  --force-device-scale-factor=1 --window-size=1200,630 \
  --virtual-time-budget=4000 \
  --screenshot=assets/img/share-card.jpg \
  http://localhost:8000/share-card.html
python3 build.py
```

The image contains the title "Life and memory of Lori Burke Rahm" at the top and
"www.loriburke.life" at the bottom right.

**Name spelling to confirm:** the share-card request used "Lori Burke-Rahm"
(with a hyphen), while the obituary and the rest of the site use "Lori Burke
Rahm" (no hyphen). The current share card follows the obituary. If the family
wants the hyphen, change the text in `share-card.html`, regenerate the image,
and rebuild.

## Checking the build

```bash
python3 verify.py
```

This checks that all 16 obituary paragraphs match `content.json`
character-for-character, that every family name appears, that the metadata is
present, and that every external link opens in a new tab.

## What is still missing or needs confirmation

- **Service day, date, time, and address:** still "to be announced." Fill in
  `content.json` as described above.
- **Direct McCann-Healey obituary URL:** the Condolences link currently points
  to the funeral home's obituaries page, as instructed, until a direct URL is
  supplied.
- **Share-card hyphen:** see the note above.
- **Google Photos freshness:** the 580-photo list is a snapshot of the public
  album. New album photos will not appear automatically; refresh the list and
  rebuild.

## Files

| Path | Purpose |
|---|---|
| `content.json` | The single editable content file |
| `build.py` | Generates the site into `dist/` |
| `dist/` | The complete deployable website |
| `assets/` | Source images, fonts, CSS, and JavaScript |
| `source-photos/` | Original supplied photos (not deployed) |
| `share-card.html` | Source layout for the 1200 × 630 share image |
| `verify.py` | Content and metadata checks |
| `README.md` | This guide |

## Fonts

- **Lora** for headings and the hero line
- **Atkinson Hyperlegible** for body text

Both are self-hosted as Latin-subset WOFF2 files, so the page does not call
Google Fonts at runtime. Both are licensed under the SIL Open Font License 1.1;
the license text is in `assets/fonts/OFL.txt`.

## Design notes

- Warm white, sand, sea-glass, and deep navy, drawn from the Jersey shore.
- Mobile-first; body text is 19px; tap targets are at least 44px.
- Gentle fade-ins only, disabled when the visitor prefers reduced motion.
- A print stylesheet prints the obituary cleanly on two Letter pages.
- External links open in a new tab.
- No home address, personal email address, Venmo links, payment buttons, or
  embedded donation widgets.
