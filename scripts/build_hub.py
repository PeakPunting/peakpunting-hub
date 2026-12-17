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
RESULTS_DIR = ROOT / "results"
RESULTS_INDEX = RESULTS_DIR / "index.json"
ROOT_RESULTS = ROOT / "results.html"
RESEARCH_DIR = ROOT / "research"
RESEARCH_INDEX = RESEARCH_DIR / "index.json"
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

RESULTS_SHEET_URL = (
    "https://docs.google.com/spreadsheets/d/1EZ0BL9PVbNjV6ZEnL3XECDi6TUWt9Ow4wzAVyBy4YTw/edit"
)

RESULTS_BTN_HTML = (
    '<a id="pp-results-link" href="../results.html" '
    'class="touch-target px-3 py-1 rounded-full border border-[#10b981] '
    'bg-[var(--content)] hover:bg-[var(--accent)] text-[#10b981] '
    'font-bold cursor-pointer no-underline" '
    'title="Open Peak Punting Latest Results &amp; Archive">&#128202; Results</a>'
)

EARLY_MARKETS_BTN_HTML = (
    '<a id="pp-early-link" href="../early-markets.html" '
    'class="touch-target px-3 py-1 rounded-full border border-[#f59e0b] '
    'bg-[var(--content)] hover:bg-[var(--accent)] text-[#f59e0b] '
    'font-bold cursor-pointer no-underline" '
    'title="Open V5.3 Early Markets, Speed Maps, Big Firmers &amp; AU Futures">&#9889; Early Markets</a>'
)


def _executioner_btn_html(is_root: bool = False) -> str:
    res_dir = Path(__file__).resolve().parent.parent / "research"
    briefings = sorted(res_dir.glob("executioner-20*-briefing.html"))
    target = briefings[-1].name if briefings else "the-executioner-v2-rundown.html"
    prefix = "research/" if is_root else "../research/"
    return (
        f'<a id="pp-executioner-link" href="{prefix}{target}" '
        'class="touch-target px-3 py-1 rounded-full border border-[#ef4444] '
        'bg-[var(--content)] hover:bg-[var(--accent)] text-[#f87171] '
        'font-bold cursor-pointer no-underline" '
        'title="Open The Executioner V2 Daily Briefing (Live Odds · 1 unit Flat)">&#9876;&#65039; Executioner</a>'
    )

RESEARCH_BTN_HTML = (
    '<a id="pp-research-link" href="../research.html" '
    'class="touch-target px-3 py-1 rounded-full border border-[var(--border)] '
    'bg-[var(--content)] hover:bg-[var(--accent)] text-[var(--foreground)] '
    'font-semibold cursor-pointer no-underline" '
    'title="Browse PeakPunting research &amp; articles">&#128218; Research</a>'
)

ARCHIVE_BTN_HTML = (
    '<a id="pp-archive-link" href="../archive.html" '
    'class="touch-target px-3 py-1 rounded-full border border-[var(--border)] '
    'bg-[var(--content)] hover:bg-[var(--accent)] text-[var(--foreground)] '
    'font-semibold cursor-pointer no-underline" '
    'title="Browse historical raceday archive">&#128197; Archive</a>'
)

CF_ANALYTICS_SNIPPET = (
    "<!-- Cloudflare Web Analytics -->"
    "<script type='module' src='https://static.cloudflareinsights.com/beacon.min.js' "
    'data-cf-beacon=\'{"token": "b51ac2c1212445f3b3f209a8c5287ca2"}\'></script>'
    "<!-- End Cloudflare Web Analytics -->"
)


def inject_analytics(content: str) -> str:
    """Idempotently inject Cloudflare Web Analytics before </body>."""
    if "static.cloudflareinsights.com/beacon.min.js" in content:
        return content
    if "</body>" in content:
        return content.replace("</body>", CF_ANALYTICS_SNIPPET + "\n</body>", 1)
    return content + "\n" + CF_ANALYTICS_SNIPPET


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

    # 3. Inject Early Markets, Results, Research, Archive & Executioner links
    if '<nav id="pp-site-nav"' in content:
        if 'id="pp-early-link"' not in content:
            clean_nav = (
                '<span class="pp-nav-link pp-nav-active">Today&rsquo;s Card</span>'
                '<a id="pp-early-link" href="../early-markets.html" class="pp-nav-link">Early Markets</a>'
                '<a id="pp-results-link" href="../results.html" class="pp-nav-link">Results</a>'
                '<a id="pp-research-link" href="../research.html" class="pp-nav-link">Research</a>'
                '<a id="pp-archive-link" href="../archive.html" class="pp-nav-link">Archive</a>'
            )
            content = content.replace(
                '<span class="pp-nav-link pp-nav-active">Today&rsquo;s Card</span>',
                clean_nav,
                1,
            )
        if '<span id="pp-exec-slot"></span>' in content:
            res_dir = Path(__file__).resolve().parent.parent / "research"
            briefings = sorted(res_dir.glob("executioner-20*-briefing.html"))
            target = briefings[-1].name if briefings else "the-executioner-v2-rundown.html"
            exec_cta = (
                f'<a id="pp-executioner-link" href="../research/{target}" '
                'class="pp-btn-exec" title="Open The Executioner V2 Daily Briefing (Live Odds · 1 unit Flat)">'
                '&#9876;&#65039; Executioner</a>'
            )
            content = content.replace('<span id="pp-exec-slot"></span>', exec_cta, 1)
        return inject_analytics(content)

    has_results = (
        'id="pp-results-link"' in content
        or "1EZ0BL9PVbNjV6ZEnL3XECDi6TUWt9Ow4wzAVyBy4YTw" in content
    )
    if 'id="pp-archive-link"' not in content:
        btns = [EARLY_MARKETS_BTN_HTML] + ([] if has_results else [RESULTS_BTN_HTML]) + [RESEARCH_BTN_HTML, ARCHIVE_BTN_HTML]
        nav_btns = "\n        ".join(btns)
        if '<button id="export-csv-btn"' in content:
            content = content.replace(
                '<button id="export-csv-btn"',
                nav_btns + '\n        <button id="export-csv-btn"',
                1,
            )
        elif '<button id="theme-toggle-btn"' in content:
            content = content.replace(
                '<button id="theme-toggle-btn"',
                nav_btns + '\n        <button id="theme-toggle-btn"',
                1,
            )
        elif "</body>" in content:
            floating = (
                '<div style="position:fixed;bottom:14px;right:14px;z-index:9999;display:flex;gap:6px">'
                + "".join(btns)
                + "</div>\n</body>"
            )
            content = content.replace("</body>", floating, 1)
    else:
        if 'id="pp-research-link"' not in content:
            content = content.replace(
                '<a id="pp-archive-link"',
                RESEARCH_BTN_HTML + '\n        <a id="pp-archive-link"',
                1,
            )
        if not has_results:
            anchor = '<a id="pp-research-link"' if '<a id="pp-research-link"' in content else '<a id="pp-archive-link"'
            content = content.replace(
                anchor,
                RESULTS_BTN_HTML + "\n        " + anchor,
                1,
            )
    if 'id="pp-early-link"' not in content:
        for anchor in ('<a id="pp-results-link"', '<a id="pp-research-link"', '<a id="pp-archive-link"'):
            if anchor in content:
                content = content.replace(
                    anchor,
                    EARLY_MARKETS_BTN_HTML + "\n        " + anchor,
                    1,
                )
                break
    if 'id="pp-executioner-link"' not in content:
        exec_btn = _executioner_btn_html(is_root=False)
        for anchor in ('<a id="pp-early-link"', '<a id="pp-results-link"', '<a id="pp-research-link"', '<a id="pp-archive-link"'):
            if anchor in content:
                content = content.replace(
                    anchor,
                    exec_btn + "\n        " + anchor,
                    1,
                )
                break

    return inject_analytics(content)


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
      <a class="secondary" href="early-markets.html">&#9889; Early Markets</a>
      <a class="secondary" href="archive.html">Browse Archive</a>
    </div>
  </div>
</body>
</html>
"""
    ROOT_INDEX.write_text(html_doc, encoding="utf-8")


def parse_frontmatter(raw: str) -> tuple[dict[str, str], str]:
    """Parse simple YAML-style frontmatter at top of a Markdown file."""
    if not raw.startswith("---"):
        return {}, raw
    lines = raw.splitlines()
    end_idx = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end_idx = i
            break
    if end_idx is None:
        return {}, raw
    meta: dict[str, str] = {}
    for line in lines[1:end_idx]:
        if ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip().lower()] = v.strip().strip('"').strip("'")
    body = "\n".join(lines[end_idx + 1 :]).lstrip("\n")
    return meta, body


def _inline_md(text: str) -> str:
    """Convert inline markdown (code, math, links, bold, italic) safely."""
    placeholders: list[str] = []

    def _save_code(m: re.Match) -> str:
        idx = len(placeholders)
        code_txt = m.group(1).replace(r"\$", "$")
        placeholders.append(
            f'<code class="px-1.5 py-0.5 rounded bg-[var(--content)] border border-[var(--border)] text-[var(--primary)] font-mono text-[0.88em]">{html_lib.escape(code_txt)}</code>'
        )
        return f"\x00PH{idx}\x00"

    def _save_math(m: re.Match) -> str:
        idx = len(placeholders)
        placeholders.append(f'<span class="math-block">{html_lib.escape(m.group(0))}</span>')
        return f"\x00PH{idx}\x00"

    text = re.sub(r"`([^`]+)`", _save_code, text)
    text = re.sub(r"\$\$.+?\$\$", _save_math, text)
    text = text.replace(r"\$", "$")
    text = html_lib.escape(text)
    text = re.sub(
        r"\[([^\]]+)\]\((https?://[^)\s]+|[^)\s]+)\)",
        r'<a href="\2" class="text-[var(--primary)] underline hover:opacity-80">\1</a>',
        text,
    )
    text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", text)
    for idx, val in enumerate(placeholders):
        text = text.replace(f"\x00PH{idx}\x00", val)
    return text


ALERT_STYLES = {
    "NOTE": ("border-[var(--primary)] bg-[var(--content)]", "text-[var(--primary)]", "NOTE"),
    "TIP": ("border-[#10b981] bg-[rgba(16,185,129,0.08)]", "text-[#10b981]", "TIP"),
    "IMPORTANT": ("border-[#a78bfa] bg-[rgba(167,139,250,0.08)]", "text-[#a78bfa]", "IMPORTANT"),
    "WARNING": ("border-[#f59e0b] bg-[rgba(245,158,11,0.08)]", "text-[#f59e0b]", "WARNING"),
    "CAUTION": ("border-[#f43f5e] bg-[rgba(244,63,94,0.08)]", "text-[#f43f5e]", "CAUTION"),
}


def md_to_html(md_text: str) -> str:
    """Zero-dependency Markdown-to-HTML renderer for PeakPunting research articles."""
    lines = md_text.splitlines()
    out: list[str] = []
    i = 0
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        if not stripped:
            i += 1
            continue

        # Standalone display math block $$...$$
        if stripped.startswith("$$") and stripped.endswith("$$") and len(stripped) > 4:
            out.append(f'<div class="my-3 overflow-x-auto text-center">{html_lib.escape(stripped)}</div>')
            i += 1
            continue

        # Fenced code block (including mermaid)
        if stripped.startswith("```"):
            lang = stripped[3:].strip().lower()
            code_lines: list[str] = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i])
                i += 1
            i += 1
            if lang == "mermaid":
                out.append(
                    '<div class="my-4 p-4 rounded-xl bg-[var(--content)] border border-[var(--border)] overflow-x-auto"><pre class="mermaid text-center">'
                    + html_lib.escape("\n".join(code_lines))
                    + "</pre></div>"
                )
            else:
                out.append(
                    '<pre class="p-3.5 rounded-lg bg-[var(--content)] border border-[var(--border)] overflow-x-auto text-xs font-mono leading-relaxed my-3"><code>'
                    + html_lib.escape("\n".join(code_lines))
                    + "</code></pre>"
                )
            continue

        # Horizontal rule
        if re.match(r"^([-*_])\1{2,}$", stripped):
            out.append('<hr class="border-[var(--card-border)] my-5" />')
            i += 1
            continue

        # Headings
        hm = re.match(r"^(#{1,4})\s+(.*)$", stripped)
        if hm:
            lvl = len(hm.group(1))
            cls = {
                1: "text-xl sm:text-2xl font-extrabold mt-2 mb-3 text-[var(--foreground)]",
                2: "text-lg sm:text-xl font-bold mt-6 mb-2.5 text-[var(--primary)] border-b border-[var(--card-border)] pb-1.5",
                3: "text-base font-bold mt-4 mb-2 text-[var(--foreground)]",
                4: "text-sm font-bold uppercase tracking-wider mt-3 mb-1.5 text-[var(--muted-foreground)]",
            }[lvl]
            out.append(f'<h{lvl} class="{cls}">{_inline_md(hm.group(2))}</h{lvl}>')
            i += 1
            continue

        # Blockquote / GitHub Alert
        if stripped.startswith(">"):
            bq: list[str] = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                bq.append(lines[i].strip().lstrip(">").strip())
                i += 1
            alert_m = re.match(r"^\[!(NOTE|TIP|IMPORTANT|WARNING|CAUTION)\]\s*(.*)$", bq[0], re.IGNORECASE) if bq else None
            if alert_m:
                kind = alert_m.group(1).upper()
                box_cls, lbl_cls, lbl = ALERT_STYLES[kind]
                rest = ([alert_m.group(2)] if alert_m.group(2) else []) + bq[1:]
                body_joined = "<br/>".join(_inline_md(x) for x in rest if x)
                out.append(
                    f'<div class="border-l-4 {box_cls} px-4 py-3 rounded-r-lg my-4 text-sm leading-relaxed">'
                    f'<div class="font-mono text-[11px] font-extrabold uppercase tracking-wider mb-1 {lbl_cls}">{lbl}</div>'
                    f'<div class="text-[var(--foreground)]">{body_joined}</div></div>'
                )
            else:
                out.append(
                    '<blockquote class="border-l-4 border-[var(--primary)] bg-[var(--content)] px-4 py-2.5 rounded-r-lg my-3 text-sm text-[var(--muted-foreground)]">'
                    + "<br/>".join(_inline_md(x) for x in bq)
                    + "</blockquote>"
                )
            continue

        # Markdown table
        if "|" in stripped and i + 1 < len(lines) and re.match(r"^\s*\|?[\s:-]+\|", lines[i + 1]):
            hdr_cells = [c.strip() for c in stripped.strip("|").split("|")]
            i += 2  # skip header and separator
            rows: list[list[str]] = []
            while i < len(lines) and "|" in lines[i].strip():
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            thead = "".join(f'<th class="text-left px-3 py-2 text-xs font-mono uppercase tracking-wider text-[var(--muted-foreground)] border-b border-[var(--border)]">{_inline_md(c)}</th>' for c in hdr_cells)
            tbody = "".join(
                '<tr class="border-b border-[var(--card-border)]">'
                + "".join(f'<td class="px-3 py-2 text-xs sm:text-sm">{_inline_md(c)}</td>' for c in r)
                + "</tr>"
                for r in rows
            )
            out.append(
                f'<div class="overflow-x-auto my-4 rounded-lg border border-[var(--border)]"><table class="w-full border-collapse bg-[var(--content)]"><thead><tr>{thead}</tr></thead><tbody>{tbody}</tbody></table></div>'
            )
            continue

        # Unordered / Ordered list (supports indented sub-items)
        if re.match(r"^[-*]\s+", stripped) or re.match(r"^\d+\.\s+", stripped):
            is_ol = bool(re.match(r"^\d+\.\s+", stripped))
            tag = "ol" if is_ol else "ul"
            list_cls = "list-decimal" if is_ol else "list-disc"
            items: list[str] = []
            while i < len(lines):
                raw_ln = lines[i]
                st_ln = raw_ln.strip()
                if not st_ln:
                    break
                indent = len(raw_ln) - len(raw_ln.lstrip(" "))
                lm_top = re.match(r"^(?:\d+\.|[-*])\s+(.*)$", st_ln)
                if lm_top:
                    if indent >= 2 and items:
                        items[-1] += f'<div class="pl-4 mt-1 text-xs sm:text-sm text-[var(--muted-foreground)]">&bull; {_inline_md(lm_top.group(1))}</div>'
                    else:
                        items.append(_inline_md(lm_top.group(1)))
                    i += 1
                elif indent >= 2 and items:
                    items[-1] += f" {_inline_md(st_ln)}"
                    i += 1
                else:
                    break
            li_html = "".join(f'<li class="leading-relaxed">{it}</li>' for it in items)
            out.append(f'<{tag} class="{list_cls} pl-5 space-y-1.5 my-3 text-sm sm:text-[15px]">{li_html}</{tag}>')
            continue

        # Paragraph
        para: list[str] = []
        while i < len(lines) and lines[i].strip() and not re.match(r"^(#{1,4}\s|```|>|[-*]\s|\d+\.\s|[-*_]{3,}|\$\$)", lines[i].strip()):
            para.append(lines[i].strip())
            i += 1
        out.append(f'<p class="text-sm sm:text-[15px] leading-relaxed my-3 text-[var(--foreground)]">{_inline_md(" ".join(para))}</p>')

    return "\n".join(out)


def render_research_article(md_path: Path) -> dict:
    """Render a research/*.md file into research/<slug>.html and return its index metadata."""
    raw = md_path.read_text(encoding="utf-8", errors="replace")
    meta, body = parse_frontmatter(raw)

    slug = md_path.stem
    date_m = re.match(r"^(20\d{2}-\d{2}-\d{2})", slug)
    date_str = meta.get("date") or (date_m.group(1) if date_m else dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d"))
    try:
        parsed_date = dt.date.fromisoformat(date_str)
    except ValueError:
        parsed_date = dt.date.today()
        date_str = parsed_date.isoformat()

    h1_m = re.search(r"^#\s+(.+)$", body, re.MULTILINE)
    title = meta.get("title") or (h1_m.group(1).strip() if h1_m else slug.replace("-", " ").title())
    category = meta.get("category") or "Research"
    author = meta.get("author") or "PeakPunting (@peakpunting)"
    tags = [t.strip() for t in meta.get("tags", "").split(",") if t.strip()]
    featured = meta.get("featured", "").lower() in ("true", "yes", "1")

    plain_words = len(re.findall(r"\w+", body))
    read_minutes = max(1, round(plain_words / 200))

    summary = meta.get("summary")
    if not summary:
        for ln in body.splitlines():
            s = ln.strip()
            if s and not s.startswith("#") and not s.startswith("|") and not s.startswith("```"):
                summary = re.sub(r"[*_`]", "", s)[:180]
                break
        summary = summary or title

    body_html = md_to_html(body)
    tags_html = "".join(
        f'<span class="px-2 py-0.5 rounded bg-[var(--content)] border border-[var(--border)] text-[var(--muted-foreground)] font-mono text-[10px]">{html_lib.escape(t)}</span>'
        for t in tags
    )

    extra_head = ""
    extra_scripts = ""
    if 'class="mermaid' in body_html:
        extra_scripts += (
            '<script type="module">\n'
            'import mermaid from "https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.esm.min.mjs";\n'
            'mermaid.initialize({ startOnLoad: true, theme: "dark" });\n'
            '</script>\n'
        )
    if "$$" in body_html:
        extra_head += '<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.css" />\n'
        extra_scripts += (
            '<script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.js"></script>\n'
            '<script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/contrib/auto-render.min.js" '
            'onload="renderMathInElement(document.body,{delimiters:[{left:\'$$\',right:\'$$\',display:true}],ignoredTags:[\'script\',\'noscript\',\'style\',\'textarea\',\'pre\',\'code\']});"></script>\n'
        )

    page_html = f"""<!DOCTYPE html>
<html lang="en" data-theme="dark">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover" />
<meta name="apple-mobile-web-app-capable" content="yes" />
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent" />
<meta name="apple-mobile-web-app-title" content="PeakPunting" />
<meta name="mobile-web-app-capable" content="yes" />
<meta name="theme-color" content="#0A0D12" />
<link rel="manifest" href="../manifest.json" />
<link rel="icon" type="image/png" sizes="192x192" href="../icons/icon-192.png" />
<link rel="apple-touch-icon" href="../icons/icon-192.png" />
<title>{html_lib.escape(title)} — PeakPunting Research</title>
<script src="https://cdn.tailwindcss.com"></script>
{extra_head}<style>
:root,[data-theme="dark"]{{--background:#0a0d12;--foreground:#f1f5f9;--card:#11161f;--content:#161d2a;--muted-foreground:#8b98ab;--border:#253145;--card-border:#1c2433;--primary:#38bdf8;--primary-foreground:#05131d;--secondary:#152538;--secondary-foreground:#7dd3fc;--accent:rgba(56,189,248,.12);--success:#10b981;}}
[data-theme="light"]{{--background:#f3f6fa;--foreground:#0f172a;--card:#ffffff;--content:#f8fafc;--muted-foreground:#475569;--border:#cbd5e1;--card-border:#e2e8f0;--primary:#0284c7;--primary-foreground:#ffffff;--secondary:#e0f2fe;--secondary-foreground:#0369a1;--accent:#e0f2fe;--success:#059669;}}
body{{background:var(--background);color:var(--foreground);font-family:ui-sans-serif,system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;padding-bottom:max(24px,env(safe-area-inset-bottom));}}
</style>
</head>
<body data-theme="dark" class="bg-[var(--background)] text-[var(--foreground)] antialiased m-0 p-2.5 sm:p-5">
<div class="max-w-4xl mx-auto space-y-4">
  <header class="bg-[var(--card)] border border-[var(--border)] rounded-xl p-3.5 sm:p-4 flex flex-wrap items-center justify-between gap-2.5">
    <div class="flex items-center gap-2.5">
      <img src="../icons/icon-192.png" alt="PeakPunting" class="w-9 h-9 rounded-lg border border-[var(--border)]" />
      <span class="px-2 py-0.5 rounded bg-[#0A0D12] text-[#38BDF8] border border-[#1E3A5F] text-[10px] font-mono font-extrabold tracking-wider uppercase">PEAK PUNTING // RESEARCH</span>
    </div>
    <div class="flex flex-wrap items-center gap-2 text-xs">
      <a href="../research.html" class="px-3 py-1.5 rounded-full border border-[var(--border)] bg-[var(--content)] hover:bg-[var(--accent)] text-[var(--foreground)] font-semibold no-underline">&larr; All Research</a>
      <a href="../index.html" class="px-3 py-1.5 rounded-full bg-[var(--primary)] text-[var(--primary-foreground)] font-bold no-underline">Latest Raceday</a>
      <a href="../early-markets.html" class="px-3 py-1.5 rounded-full border border-[#f59e0b] bg-[var(--content)] hover:bg-[var(--accent)] text-[#f59e0b] font-bold no-underline" title="Open V5.3 Early Markets, Speed Maps, Big Firmers &amp; AU Futures">&#9889; Early Markets</a>
      <a href="{RESULTS_SHEET_URL}" target="_blank" rel="noopener noreferrer" class="px-3 py-1.5 rounded-full border border-[#10b981] bg-[var(--content)] hover:bg-[var(--accent)] text-[#10b981] font-bold no-underline" title="Open Peak Punting Live Results in Google Sheets">&#128202; Results</a>
      <a href="../archive.html" class="px-3 py-1.5 rounded-full border border-[var(--border)] bg-[var(--content)] hover:bg-[var(--accent)] text-[var(--foreground)] font-semibold no-underline">&#128197; Archive</a>
      <button id="theme-toggle-btn" class="px-3 py-1.5 rounded-full border border-[var(--primary)] bg-[var(--content)] text-[var(--primary)] font-bold cursor-pointer">&#9728; Light Mode</button>
    </div>
  </header>

  <article class="bg-[var(--card)] border border-[var(--border)] rounded-xl p-4 sm:p-7 space-y-4 shadow-sm">
    <div class="space-y-2 pb-4 border-b border-[var(--card-border)]">
      <div class="flex flex-wrap items-center gap-2 text-xs">
        <span class="px-2.5 py-0.5 rounded-full bg-[var(--secondary)] text-[var(--secondary-foreground)] font-bold uppercase tracking-wider">{html_lib.escape(category)}</span>
        <span class="font-mono text-[var(--muted-foreground)]">{parsed_date.strftime("%d %b %Y")}</span>
        <span class="font-mono text-[var(--muted-foreground)]">&bull; {read_minutes} min read</span>
        <span class="font-mono text-[var(--muted-foreground)]">&bull; {html_lib.escape(author)}</span>
      </div>
      {f'<div class="flex flex-wrap gap-1.5 pt-1">{tags_html}</div>' if tags_html else ''}
    </div>
    <div class="prose-content">
      {body_html}
    </div>
  </article>
</div>
<script>
const tb=document.getElementById("theme-toggle-btn");
if(tb)tb.addEventListener("click",()=>{{const d=document.documentElement.getAttribute("data-theme")==="dark";const m=d?"light":"dark";document.documentElement.setAttribute("data-theme",m);document.body.setAttribute("data-theme",m);tb.textContent=d?"☾ Dark Mode":"☀ Light Mode";}});
</script>
{extra_scripts}{CF_ANALYTICS_SNIPPET}</body>
</html>
"""
    out_path = RESEARCH_DIR / f"{slug}.html"
    out_path.write_text(page_html, encoding="utf-8")

    return {
        "slug": slug,
        "title": title,
        "date": date_str,
        "display_date": parsed_date.strftime("%d %b %Y"),
        "year": parsed_date.year,
        "category": category,
        "author": author,
        "summary": summary,
        "tags": tags,
        "featured": featured,
        "read_minutes": read_minutes,
        "path": f"research/{out_path.name}",
    }


def build_research() -> int:
    """Build all research/*.md into HTML pages and rebuild research/index.json."""
    RESEARCH_DIR.mkdir(parents=True, exist_ok=True)
    articles: list[dict] = []
    rendered_htmls: set[str] = set()

    for md_file in sorted(RESEARCH_DIR.glob("*.md")):
        meta = render_research_article(md_file)
        articles.append(meta)
        rendered_htmls.add(f"{md_file.stem}.html")

    # Also index any standalone .html articles placed directly in research/
    for html_file in sorted(RESEARCH_DIR.glob("*.html")):
        if html_file.name in rendered_htmls or html_file.name == "index.html":
            continue
        raw = html_file.read_text(encoding="utf-8", errors="replace")
        patched_raw = inject_analytics(raw)
        if patched_raw != raw:
            html_file.write_text(patched_raw, encoding="utf-8")
        head_snip = raw[:20000]
        tm = re.search(r"<title[^>]*>(.*?)</title>", head_snip, re.IGNORECASE | re.DOTALL)
        title = strip_tags(tm.group(1)) if tm else html_file.stem.replace("-", " ").title()
        dm = re.match(r"^(20\d{2}-\d{2}-\d{2})", html_file.stem)
        date_str = dm.group(1) if dm else dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d")
        parsed_date = dt.date.fromisoformat(date_str)
        sub_m = re.search(r'<div[^>]*class=["\'][^"\']*\bsub\b[^"\']*["\'][^>]*>(.*?)</div>', head_snip, re.IGNORECASE | re.DOTALL)
        meta_m = re.search(r'<meta[^>]*name=["\']description["\'][^>]*content=["\']([^"\']+)["\']', head_snip, re.IGNORECASE)
        summary = strip_tags(sub_m.group(1)) if sub_m else (strip_tags(meta_m.group(1)) if meta_m else title)
        articles.append({
            "slug": html_file.stem,
            "title": title,
            "date": date_str,
            "display_date": parsed_date.strftime("%d %b %Y"),
            "year": parsed_date.year,
            "category": "Performance & Audit",
            "author": "PeakPunting (@peakpunting)",
            "summary": summary,
            "tags": ["Interactive Chart"],
            "featured": False,
            "read_minutes": 3,
            "path": f"research/{html_file.name}",
        })

    articles.sort(key=lambda a: (a["date"], a["slug"]), reverse=True)
    payload = {
        "generated_at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "count": len(articles),
        "latest": articles[0]["path"] if articles else None,
        "articles": articles,
    }
    RESEARCH_INDEX.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return len(articles)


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
    today_aedt = dt.datetime.now(dt.timezone(dt.timedelta(hours=11))).strftime("%Y-%m-%d")
    main_candidates = [c for c in cards if not (c.get("edition") and c.get("date", "") > today_aedt)]
    latest = main_candidates[0] if main_candidates else (cards[0] if cards else None)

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

    # 5. Build research articles & research/index.json
    res_count = build_research()

    # 6. Build results archive index & root results.html redirector
    rep_count = build_results()

    print(f"Indexed {len(cards)} card(s), {rep_count} results report(s), and {res_count} research article(s). Latest card: {index_payload['latest']}")
    return 0


def build_results() -> int:
    """Index results/YYYY-MM-DD.html reports, write results/index.json, and update root results.html."""
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    iso_re = re.compile(r"^(20\d{2}-\d{2}-\d{2})(?:-[a-z0-9-]+)?\.html$")
    files = sorted(
        (p for p in RESULTS_DIR.iterdir() if p.is_file() and iso_re.match(p.name)),
        key=lambda p: p.name,
        reverse=True,
    )
    reports = []
    for p in files:
        m = iso_re.match(p.name)
        d_str = m.group(1) if m else p.stem
        try:
            d_obj = dt.datetime.strptime(d_str, "%Y-%m-%d")
            disp = d_obj.strftime("%a %d %b %Y")
        except Exception:
            disp = d_str
        raw = p.read_text(encoding="utf-8", errors="ignore")[:8000]
        tm = re.search(r"<title[^>]*>(.*?)</title>", raw, re.IGNORECASE | re.DOTALL)
        title = html_lib.unescape(tm.group(1).strip()) if tm else f"Results Report — {disp}"
        reports.append({
            "date": d_str,
            "display_date": disp,
            "title": title,
            "path": f"results/{p.name}",
        })
    latest = reports[0] if reports else None
    payload = {
        "generated_at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "count": len(reports),
        "latest": latest["path"] if latest else None,
        "latest_date": latest["date"] if latest else None,
        "reports": reports,
    }
    RESULTS_INDEX.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    if latest:
        latest_path = latest["path"]
        latest_label = f"{latest['display_date']} — {latest['title']}"
        html_doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover" />
<meta name="theme-color" content="#080B10" />
<meta http-equiv="Cache-Control" content="no-cache, no-store, must-revalidate" />
<meta http-equiv="Pragma" content="no-cache" />
<meta http-equiv="Expires" content="0" />
<link rel="manifest" href="manifest.json" />
<link rel="icon" type="image/png" sizes="192x192" href="icons/icon-192.png" />
<title>PeakPunting Hub — Latest Results</title>
<style>
  :root {{ color-scheme: dark; }}
  body {{ margin:0; min-height:100vh; display:grid; place-items:center; background:#080B10; color:#F1F5F9; font-family:Inter,system-ui,-apple-system,sans-serif; padding:24px; }}
  .box {{ max-width:440px; width:100%; background:#111722; border:1px solid #243247; border-radius:16px; padding:28px 24px; text-align:center; }}
  img {{ width:56px; height:56px; border-radius:14px; margin-bottom:14px; border:1px solid #243247; }}
  h1 {{ margin:0 0 6px; font-size:18px; font-weight:700; }}
  p {{ margin:0 0 18px; font-size:13px; color:#8B98AB; }}
  .actions {{ display:flex; gap:10px; justify-content:center; flex-wrap:wrap; }}
  a {{ display:inline-block; padding:10px 16px; border-radius:10px; font-size:13px; font-weight:700; text-decoration:none; }}
  a.primary {{ background:#10B981; color:#04150E; }}
  a.secondary {{ background:#0D121B; color:#F1F5F9; border:1px solid #243247; }}
</style>
<script>
  (function () {{
    var FALLBACK = {json.dumps(latest_path)};
    fetch("results/index.json?t=" + Date.now(), {{ cache: "no-store" }})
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
    <h1>Opening Latest Results Report&hellip;</h1>
    <p>{html_lib.escape(latest_label)}</p>
    <div class="actions">
      <a class="primary" href="{latest_path}">Open Latest Results</a>
      <a class="secondary" href="results-archive.html">&#128202; Results Archive</a>
      <a class="secondary" href="index.html">Latest Raceday</a>
    </div>
  </div>
</body>
</html>
"""
        ROOT_RESULTS.write_text(html_doc, encoding="utf-8")
    return len(reports)


if __name__ == "__main__":
    raise SystemExit(main())
