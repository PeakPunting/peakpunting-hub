#!/usr/bin/env python3
"""
PeakPunting Hub Builder
-----------------------
Normalizes daily raceday dashboard HTML (or ZIP archives containing HTML) into
`archive/YYYY-MM-DD.html`, ensures Tailwind CDN + PWA tags + Archive nav link,
rebuilds `archive/index.json`, and updates root `index.html` to open the latest card.

Usage:
  python3 scripts/build_hub.py [optional_file_or_zip ...]
"""

from __future__ import annotations

import datetime as dt
import html as html_lib
import json
import os
import re
import shutil
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ARCHIVE_DIR = ROOT / "archive"
INDEX_JSON = ARCHIVE_DIR / "index.json"
ROOT_INDEX = ROOT / "index.html"

OLD_TAILWIND_RE = re.compile(
    r'<script\s+src=["\']https://www\.gstatic\.com/antigravity/web/dev/tailwindcss\.min\.js["\']\s*></script>',
    re.IGNORECASE,
)
CDN_TAILWIND = '<script src="https://cdn.tailwindcss.com"></script>'

MONTH_MAP = {
    "jan": 1, "january": 1,
    "feb": 2, "february": 2,
    "mar": 3, "march": 3,
    "apr": 4, "april": 4,
    "may": 5,
    "jun": 6, "june": 6,
    "jul": 7, "july": 7,
    "aug": 8, "august": 8,
    "sep": 9, "sept": 9, "september": 9,
    "oct": 10, "october": 10,
    "nov": 11, "november": 11,
    "dec": 12, "december": 12,
}

ARCHIVE_BTN_HTML = (
    '<a id="pp-archive-link" href="../archive.html" '
    'class="touch-target px-3 py-1 rounded-full border border-[var(--border)] '
    'bg-[var(--content)] hover:bg-[var(--accent)] text-[var(--foreground)] '
    'font-semibold cursor-pointer no-underline" '
    'title="Browse historical raceday archive">&#128197; Archive</a>'
)


def detect_date(filename: str, content: str) -> str:
    """Return YYYY-MM-DD detected from filename or HTML title/headline."""
    # 1. ISO date in filename: 2026-12-04 or 2026_12_04
    m = re.search(r"(20\d{2})[-_](\d{2})[-_](\d{2})", filename)
    if m:
        y, mo, d = int(m.group(1)), int(m.group(2)), int(m.group(3))
        if 1 <= mo <= 12 and 1 <= d <= 31:
            return f"{y:04d}-{mo:02d}-{d:02d}"

    # 2. DD_MMM_YYYY in filename: raceday_04_dec_2026_dashboard.html
    m = re.search(
        r"(\d{1,2})[-_\s]([A-Za-z]{3,9})[-_\s](20\d{2})", filename, re.IGNORECASE
    )
    if m:
        d = int(m.group(1))
        mo = MONTH_MAP.get(m.group(2).lower())
        y = int(m.group(3))
        if mo and 1 <= d <= 31:
            return f"{y:04d}-{mo:02d}-{d:02d}"

    # 3. DD/MM/YYYY in <title> or <h1>
    head_snip = content[:40000]
    for pat in (
        r"<title[^>]*>.*?(20\d{2})-(\d{2})-(\d{2}).*?</title>",
        r"<title[^>]*>.*?(\d{1,2})/(\d{1,2})/(20\d{2}).*?</title>",
        r"<h1[^>]*>.*?(\d{1,2})/(\d{1,2})/(20\d{2}).*?</h1>",
    ):
        m = re.search(pat, head_snip, re.IGNORECASE | re.DOTALL)
        if m:
            if len(m.group(1)) == 4:
                y, mo, d = int(m.group(1)), int(m.group(2)), int(m.group(3))
            else:
                d, mo, y = int(m.group(1)), int(m.group(2)), int(m.group(3))
            if 1 <= mo <= 12 and 1 <= d <= 31:
                return f"{y:04d}-{mo:02d}-{d:02d}"

    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d")


def patch_card_html(content: str) -> str:
    """Idempotently patch Tailwind CDN, relative PWA tags, and Archive link."""
    # 1. Swap Tailwind script if gstatic version is present
    content = OLD_TAILWIND_RE.sub(CDN_TAILWIND, content)

    # 2. Normalize manifest and icon hrefs to ../ since card lives in archive/
    content = re.sub(
        r'(<link\s+[^>]*rel=["\']manifest["\'][^>]*href=["\'])(?:\./)?manifest\.json(["\'])',
        r"\1../manifest.json\2",
        content,
        flags=re.IGNORECASE,
    )
    content = re.sub(
        r'(<link\s+[^>]*href=["\'])(?:\./)?icons/',
        r"\1../icons/",
        content,
        flags=re.IGNORECASE,
    )

    # Inject PWA tags if manifest link is missing
    if 'rel="manifest"' not in content and "rel='manifest'" not in content:
        pwa_block = (
            '<meta name="apple-mobile-web-app-title" content="PeakPunting" />\n'
            '<link rel="manifest" href="../manifest.json" />\n'
            '<link rel="icon" type="image/png" sizes="192x192" href="../icons/icon-192.png" />\n'
            '<link rel="apple-touch-icon" href="../icons/icon-192.png" />'
        )
        theme_re = re.compile(r'<meta\s+name=["\']theme-color["\'][^>]*>', re.IGNORECASE)
        if theme_re.search(content):
            content = theme_re.sub(lambda m: m.group(0) + "\n" + pwa_block, content, count=1)
        elif "</head>" in content:
            content = content.replace("</head>", pwa_block + "\n</head>", 1)

    # 3. Inject Archive link button if not already present
    if 'id="pp-archive-link"' not in content:
        if '<button id="export-csv-btn"' in content:
            content = content.replace(
                '<button id="export-csv-btn"',
                ARCHIVE_BTN_HTML + '\n        <button id="export-csv-btn"',
                1,
            )
        elif '<button id="theme-toggle-btn"' in content:
            content = content.replace(
                '<button id="theme-toggle-btn"',
                ARCHIVE_BTN_HTML + '\n        <button id="theme-toggle-btn"',
                1,
            )
        elif "</body>" in content:
            floating = (
                '<div style="position:fixed;bottom:14px;right:14px;z-index:9999">'
                + ARCHIVE_BTN_HTML
                + "</div>\n</body>"
            )
            content = content.replace("</body>", floating, 1)

    return content


def strip_tags(raw: str) -> str:
    text = re.sub(r"<[^>]+>", " ", raw)
    text = html_lib.unescape(text)
    return re.sub(r"\s+", " ", text).strip()


def extract_metadata(card_path: Path) -> dict:
    stem = card_path.stem  # YYYY-MM-DD or YYYY-MM-DD-<edition>
    m_stem = re.match(r"^(20\d{2}-\d{2}-\d{2})(?:-(.+))?$", stem)
    date_str = m_stem.group(1) if m_stem else stem
    edition = m_stem.group(2) if m_stem and m_stem.group(2) else None

    content = card_path.read_text(encoding="utf-8", errors="replace")
    head_snip = content[:45000]

    title_m = re.search(r"<title[^>]*>(.*?)</title>", head_snip, re.IGNORECASE | re.DOTALL)
    title = strip_tags(title_m.group(1)) if title_m else f"PeakPunting Raceday — {date_str}"

    h1_m = re.search(r"<h1[^>]*>(.*?)</h1>", head_snip, re.IGNORECASE | re.DOTALL)
    headline = strip_tags(h1_m.group(1)) if h1_m else title

    meetings = None
    m_meet = re.search(r"(\d+)\s+Meetings?", title + " " + headline, re.IGNORECASE)
    if m_meet:
        meetings = int(m_meet.group(1))

    races = None
    m_race = re.search(r"(\d+)\s+Races?", title + " " + headline, re.IGNORECASE)
    if m_race:
        races = int(m_race.group(1))

    tickets = None
    m_tick = re.search(r"Tickets?\s*\((\d+)\)|(\d+)\s+Active", head_snip, re.IGNORECASE)
    if m_tick:
        tickets = int(m_tick.group(1) or m_tick.group(2))

    parsed = dt.date.fromisoformat(date_str)
    size_kb = round(card_path.stat().st_size / 1024, 1)

    return {
        "date": date_str,
        "edition": edition,
        "display_date": parsed.strftime("%d %b %Y"),
        "weekday": parsed.strftime("%a"),
        "year": parsed.year,
        "month": parsed.month,
        "month_name": parsed.strftime("%B"),
        "title": title,
        "headline": headline,
        "meetings": meetings,
        "races": races,
        "tickets": tickets,
        "path": f"archive/{card_path.name}",
        "size_kb": size_kb,
    }


def _preserve_existing_as_early(dst: Path) -> None:
    """If dst (YYYY-MM-DD.html) already exists, move it to YYYY-MM-DD-early.html."""
    if not dst.exists():
        return
    early = dst.with_name(f"{dst.stem}-early{dst.suffix}")
    if early.exists():
        idx = 2
        while dst.with_name(f"{dst.stem}-early-{idx}{dst.suffix}").exists():
            idx += 1
        early = dst.with_name(f"{dst.stem}-early-{idx}{dst.suffix}")
    dst.rename(early)


def ingest_file(src: Path, remove_source: bool = False, keep_early: bool = True) -> list[Path]:
    """Ingest a single .html or .zip file into archive/YYYY-MM-DD.html."""
    ARCHIVE_DIR.mkdir(parents=True, exist_ok=True)
    ingested: list[Path] = []

    if src.suffix.lower() == ".zip":
        with zipfile.ZipFile(src, "r") as zf:
            for member in zf.namelist():
                if member.lower().endswith(".html") and not member.startswith("__MACOSX"):
                    raw_html = zf.read(member).decode("utf-8", errors="replace")
                    date_str = detect_date(Path(member).name, raw_html)
                    dst = ARCHIVE_DIR / f"{date_str}.html"
                    if keep_early:
                        _preserve_existing_as_early(dst)
                    dst.write_text(patch_card_html(raw_html), encoding="utf-8")
                    ingested.append(dst)
        if remove_source and src.exists():
            src.unlink()
    elif src.suffix.lower() == ".html":
        raw_html = src.read_text(encoding="utf-8", errors="replace")
        date_str = detect_date(src.name, raw_html)
        dst = ARCHIVE_DIR / f"{date_str}.html"
        if src.resolve() != dst.resolve():
            if keep_early:
                _preserve_existing_as_early(dst)
        patched = patch_card_html(raw_html)
        dst.write_text(patched, encoding="utf-8")
        if remove_source and src.resolve() != dst.resolve() and src.exists():
            src.unlink()
        ingested.append(dst)

    return ingested


def write_root_index(latest_card: dict | None) -> None:
    latest_path = latest_card["path"] if latest_card else "archive.html"
    latest_label = (
        f"{latest_card['display_date']} — {latest_card['headline']}"
        if latest_card
        else "PeakPunting Archive"
    )
    html_doc = f"""<!DOCTYPE html>
<html lang="en" data-theme="dark">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover" />
<meta http-equiv="Cache-Control" content="no-cache, no-store, must-revalidate" />
<meta http-equiv="Pragma" content="no-cache" />
<meta http-equiv="Expires" content="0" />
<meta name="apple-mobile-web-app-capable" content="yes" />
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent" />
<meta name="apple-mobile-web-app-title" content="PeakPunting" />
<meta name="mobile-web-app-capable" content="yes" />
<meta name="theme-color" content="#0A0D12" />
<link rel="manifest" href="manifest.json" />
<link rel="icon" type="image/png" sizes="192x192" href="icons/icon-192.png" />
<link rel="apple-touch-icon" href="icons/icon-192.png" />
<title>PeakPunting Hub — Latest Raceday Dashboard</title>
<noscript><meta http-equiv="refresh" content="0; url={latest_path}" /></noscript>
<style>
  body {{
    margin: 0;
    min-height: 100vh;
    display: grid;
    place-items: center;
    background: #0a0d12;
    color: #f1f5f9;
    font-family: ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    padding: 24px;
  }}
  .box {{
    max-width: 440px;
    width: 100%;
    background: #11161f;
    border: 1px solid #253145;
    border-radius: 14px;
    padding: 24px;
    text-align: center;
  }}
  img {{ width: 56px; height: 56px; border-radius: 12px; margin-bottom: 12px; }}
  h1 {{ margin: 0 0 6px; font-size: 18px; }}
  p {{ margin: 0 0 18px; font-size: 13px; color: #8b98ab; }}
  .actions {{ display: flex; gap: 10px; justify-content: center; flex-wrap: wrap; }}
  a {{
    display: inline-flex; align-items: center; justify-content: center;
    padding: 10px 16px; border-radius: 999px; font-size: 13px; font-weight: 700;
    text-decoration: none;
  }}
  .primary {{ background: #38bdf8; color: #05131d; }}
  .secondary {{ background: #161d2a; color: #f1f5f9; border: 1px solid #253145; }}
</style>
<script>
  (function () {{
    var FALLBACK = {json.dumps(latest_path)};
    fetch("archive/index.json?t=" + Date.now(), {{ cache: "no-store" }})
      .then(function (r) {{ return r.ok ? r.json() : Promise.reject(); }})
      .then(function (data) {{
        window.location.replace((data && data.latest) ? data.latest : FALLBACK);
      }})
      .catch(function () {{
        window.location.replace(FALLBACK);
      }});
  }})();
</script>
</head>
<body>
  <div class="box">
    <img src="icons/icon-192.png" alt="PeakPunting" />
    <h1>Opening Latest Raceday Card&hellip;</h1>
    <p>{html_lib.escape(latest_label)}</p>
    <div class="actions">
      <a class="primary" href="{latest_path}">Open Latest Card</a>
      <a class="secondary" href="archive.html">Browse Archive</a>
    </div>
  </div>
</body>
</html>
"""
    ROOT_INDEX.write_text(html_doc, encoding="utf-8")


def main() -> int:
    ARCHIVE_DIR.mkdir(parents=True, exist_ok=True)

    args = [a for a in sys.argv[1:] if a not in ("--override", "--overwrite")]
    keep_early = "--override" not in sys.argv[1:] and "--overwrite" not in sys.argv[1:]

    # 1. Ingest any CLI-specified files (HTML or ZIP)
    for arg in args:
        p = Path(arg)
        if not p.exists():
            print(f"Warning: {p} does not exist, skipping.", file=sys.stderr)
            continue
        ingest_file(p, remove_source=False, keep_early=keep_early)

    # 2. Process any raw .zip or non-ISO .html files dropped directly into archive/
    iso_re = re.compile(r"^(20\d{2}-\d{2}-\d{2})(?:-[a-z0-9-]+)?\.html$")
    for item in sorted(ARCHIVE_DIR.iterdir()):
        if item.is_file() and item.suffix.lower() in (".zip", ".html"):
            if item.name == "index.html" or iso_re.match(item.name):
                continue
            ingest_file(item, remove_source=True)

    # 3. Collect all canonical YYYY-MM-DD(.html or -edition.html) cards and rebuild index.json
    def _sort_key(p: Path) -> tuple[str, int, str]:
        m = iso_re.match(p.name)
        date_part = m.group(1) if m else p.stem
        is_primary = 1 if p.stem == date_part else 0
        return (date_part, is_primary, p.stem)

    card_files = sorted(
        (p for p in ARCHIVE_DIR.iterdir() if p.is_file() and iso_re.match(p.name)),
        key=_sort_key,
        reverse=True,
    )

    cards = [extract_metadata(p) for p in card_files]
    latest = cards[0] if cards else None

    index_payload = {
        "generated_at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "count": len(cards),
        "latest": latest["path"] if latest else None,
        "latest_date": latest["date"] if latest else None,
        "cards": cards,
    }
    INDEX_JSON.write_text(json.dumps(index_payload, indent=2) + "\n", encoding="utf-8")

    # 4. Update root index.html to redirect to latest card
    write_root_index(latest)

    print(f"Indexed {len(cards)} card(s). Latest: {index_payload['latest']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
