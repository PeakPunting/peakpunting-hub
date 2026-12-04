# PeakPunting Hub

Daily V6 Meta-Stack & V5 Command Center raceday dashboards hosted on GitHub Pages with a permanent historical archive.

## Permanent URLs

| Purpose | URL |
| --- | --- |
| **Today's Live Card** *(always redirects to the newest card)* | https://peakpunting.github.io/peakpunting-hub/ |
| **Historical Archive Browser** *(search & filter all past cards)* | https://peakpunting.github.io/peakpunting-hub/archive.html |
| **Individual Raceday Permalink** | `https://peakpunting.github.io/peakpunting-hub/archive/YYYY-MM-DD.html` |

## Daily Upload Workflow

### Option 1 — Local / CLI (1 command)
Drop your daily `.html` or `.zip` into `archive/` (or pass its path to the script):

```bash
python3 scripts/build_hub.py /path/to/raceday_05_dec_2026_dashboard.zip
git add archive index.html
git commit -m "Add raceday card 2026-12-05"
git push
```

`scripts/build_hub.py` automatically:
1. Unzips `.zip` uploads (if zipped) and detects the raceday date (`YYYY-MM-DD`) from the filename or HTML title.
2. Saves the card to `archive/YYYY-MM-DD.html` without duplicating the 1.2 MB file into root `index.html`.
3. Swaps the Tailwind script to `https://cdn.tailwindcss.com`.
4. Injects PWA `manifest.json` + icon links and the **📅 Archive** button in the dashboard header.
5. Rebuilds `archive/index.json` and updates root `index.html` to point to the latest card.

### Option 2 — GitHub Web UI (Drag & Drop)
If GitHub Actions Pages deployment is enabled, simply upload your daily `.html` or `.zip` directly into the `archive/` folder on GitHub — the workflow automatically processes, normalizes, indexes, and deploys it.
