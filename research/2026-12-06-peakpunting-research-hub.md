---
title: V6 Meta-Stack & Clean-Slate V5 — Research Hub Overview
date: 2026-12-06
category: Model & Validation
author: PeakPunting (@peakpunting)
summary: Architecture, blind-test benchmarks (14,307 races), and daily publishing workflow for the PeakPunting Research & Articles hub.
tags: V6 Meta-Stack, Clean-Slate V5, Blind Test, Methodology
featured: true
---

# V6 Meta-Stack & Clean-Slate V5 — Research Hub Overview

Welcome to the **PeakPunting Research & Articles** hub. This section houses deep-dives into model validation, track & rail bias studies, staking rules, and post-race reviews alongside the daily Command Center cards.

## Core Model Benchmarks

The Clean-Slate V5 probability engine and V6 Grand Meta-Stack staking layer are evaluated on out-of-sample blind splits:

| Metric | Value | Scope |
| --- | --- | --- |
| Training Fit | 81,888 races | Historical AU/NZ sample |
| 2026 Blind Test | 14,307 races | Strict out-of-sample |
| Blind Log Loss | 1.90085 | Probability calibration |
| Top-1 Strike Rate | 29.89% | Blind test top-rated |
| SP Fav Match | 57.3% | Market alignment |

## Strategy Layers Covered

- **V6 Grand Meta-Stack (1.5u–3.0u):** Tiered conviction staking (`V6W` / `V6L`) layered on top of V5 clean-slate pricing.
- **9AM BAF & Morning Sheet:** Early-market overlays including `Sniper Win/Plc`, `Place 75`, `Sire` angles, and `LAY_SP_9AM`.
- **Track × Rail × Condition Profiling:** Dynamic speed-map positioning (`F`, `G`, `M`, `B`) paired with track bias verdicts and prior maiden strength (`ex-STRONG` / `ex-WEAK`).

## How New Research Articles Are Published

1. Add any Markdown (`.md`) or HTML (`.html`) file inside the `research/` folder in `PeakPunting/peakpunting-hub`.
2. Include optional frontmatter (`title`, `date`, `category`, `summary`, `tags`) at the top of a `.md` file.
3. Push to `main` — the GitHub Action automatically converts `.md` files into standalone dark/light-mode article pages (`research/<slug>.html`), rebuilds `research/index.json`, and deploys to GitHub Pages.
