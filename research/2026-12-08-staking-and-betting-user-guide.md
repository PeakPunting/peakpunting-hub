---
title: Peak Punting — Complete Ratings, Selections & Staking User Guide
date: 2026-12-08
category: Strategy & Staking
author: PeakPunting (@peakpunting)
summary: How to use AU-V5.3 & NZ-V2 ratings, the 3-Tier Nested Pyramid (Sniper, Pro, Wide), 5 / Rated Price staking, and the 5-minute daily execution routine.
tags: User Guide, Staking, 3-Tier Pyramid, AU-V5.3, NZ-V2
featured: true
---

# Peak Punting (`@peakpunting`) — Complete Ratings, Selections & Staking User Guide

> **Who this guide is for:** Every punter using Peak Punting's daily **AU-V5.3 & NZ-V2** ratings dashboards, morning email cards, and 6-tab Google Drive Results Ledger. By the end of this guide, you will know **exactly which bets to place, what price to take, how much to stake, and how to run the entire process in under 5 minutes a day.**

---

## 1. How the Ratings Work (Plain-English Primer)

Every horse in every race receives three core outputs from our blind machine-learning models (**AU-V5.3** for Australia; **NZ-V2 Blend** for New Zealand):

| Rating Output | What It Means | How You Use It |
| :--- | :--- | :--- |
| **Win %** | The model's true probability that the horse wins today's race (all runners in a race sum to `100.0%`). | Measures raw winning chance (`33.3%` = 1-in-3 chance). |
| **Rated Price (`Fair \$`)** | The exact break-even odds corresponding to Win %: $$\text{Rated Price} = \frac{100}{\text{Win \%}}$$ | Your benchmark price. Anything **above** Rated Price is an **overlay**; anything **below** is an **underlay**. Also drives **`5 / Rated Price` staking**. |
| **Model Edge % (`α`)** | How much higher our model rates the horse compared to the baseline market/ratings expectation. | Confirms genuine edge (`≥ 0.0%` for AU; `≥ +2.0%` for NZ) before a bet can qualify. |

### Two Fundamentally Different Ways to Beat Racing Markets
Our engine doesn't rely on one single angle — it combines **two proven, independent edges**:

1. **Structural Conviction Backs (`9AM LOCK` — AU & NZ):**
   - Horses that stack **2 or more independent structural anchors** (e.g., *Form Edge*, *Class Drop*, *Jockey Upgrade*, *Consensus* in AU; *Form Up*, *Fastest L600*, *Class Drop*, *Track Win* in NZ) while passing all **zero-backfit loser guardrails**.
   - **Price rule:** **NOT price-dependent.** These horses win so reliably above market expectations that you can **Set & Forget at 9:00 AM** on Best of the Best (BOB), Morning Fixed, or Betfair SP (6%–10% commission) without chasing prices all day.
2. **Morning Fixed Value Overlays (`1.20× VALUE` — AU Only):**
   - Clean, top-1 or top-2 rated AU runners where the **9:00 AM Fixed Odds market opens at least `20%` above our Rated Price** (`Morning Open ≥ 1.20 × Rated Price`, scratching-adjusted) and passes all loser guardrails (blocks previous beaten favourites, 2YO chaos races, and horses ≥ 5pts off peak).
   - **Price rule:** **STRICTLY Morning Fixed / BOB ONLY.** Take the early fixed price when it triggers.

> [!CAUTION]
> **The #1 Rule of AU Overlays — Never Chase Late Exchange Drifters:**
> In Australia, `1.20×` overlays taken at **9:00 AM Fixed Odds / BOB** earn **+18.8% to +60.0% POT**. If you instead wait and back horses that drift to `≥ 1.20×` at **Closing Betfair SP**, the exact same rule *loses* **-7.0% POT** because late AU Exchange drifters reflect real pre-race negative information. **Early Fixed = Edge. Late AU Drifter = Trap.**

---

## 2. Choosing Your Tier — The 3-Tier Nested Pyramid

You don't have to juggle conflicting lists. Every single day's selections are deduplicated across **Australia + New Zealand** (100% Backs Only — zero lays) into **three clean nested tiers** (`🎯 Tier 1 ⊂ ★ Tier 2 ⊂ 🌊 Tier 3`):

```mermaid
flowchart TD
    T1["Tier 1: SNIPER (Selective)\nAU+NZ Platinum + AU Top Value 1.20x\n~15 bets/wk | 31.0% SR | +23.4% Flat POT"]
    T2["Tier 2: PRO (Recommended Default)\nAll of Sniper + AU 4-Anchor Core + NZ Pro <= $7\n~30 bets/wk | 30.2% SR | Tightest DD (-36.2u)"]
    T3["Tier 3: WIDE (Full Cleaned Volume)\nAll of Pro + AU Wide 1.20x + NZ Wide $7-$10\n~38 bets/wk | 27.0% SR | Max Total Profit (+608u)"]
    T1 --> T2 --> T3
```

### Verified Performance Comparison (2025–2026 Blind Backtest · Deduplicated AU + NZ)

| Package Tier | Weekly Volume | Strike % | Max Outs | Level `1.00u` Flat Profit (POT / Max DD) | `5 / Rated Price` Profit (POT / Max DD) | Pos Halves | Best Fit For |
| :--- | :---: | :---: | :---: | :--- | :--- | :---: | :--- |
| **🎯 Tier 1 — Selective (Sniper)** | `14.6 / wk` | **31.0%** | **17** | **+340.77u** (+23.4% · -40.5u DD) | **+363.66u** (+19.1% · -41.2u DD) | **4/4** | Highest POT, smallest bet count, clean sniping. |
| **★ Tier 2 — Recommended Pro** | `29.7 / wk` | **30.2%** | **21** | **+456.47u** (+15.4% · **-36.2u DD**) | **+509.57u** (+13.4% · -43.8u DD) | **4/4** | **Best all-round default** — high strike rate, smoothest equity curve. |
| **🌊 Tier 3 — Full Volume (Wide)** | `37.5 / wk` | 27.0% | 23 | **+608.01u** (+16.2% · -45.2u DD) | **+606.67u** (+13.6% · -52.9u DD) | **4/4** | Maximum total units & action (still keeps every loser guardrail). |

### Component Breakdown (Inside the 3 Tiers — Do Not Double-Count)

| Individual Lane | Market & Execution | Period | Bets | SR % | Level `1.00u` Flat | `5 / Rated Price` |
| :--- | :--- | :---: | :---: | :---: | :--- | :--- |
| **AU Way 1 — 4-Anchor Backs** *(L2M < 5.0L)* | AU BSP Net *(or BOB)* | 2025–2026 | 1,920 | **31.6%** | **+275.31u** (+14.3% · 4/4 H) | **+301.37u** (+12.1% · 4/4 H) |
| **AU Way 2 — TOP VALUE `1.20×`** *(Rk 1 · ≤ \$5)* | AU Morning Open | 2026 YTD | 250 | **24.8%** | **+76.47u** (+30.6% · -15.0u DD) | **+96.33u** (+25.4% · 2/2 H) |
| **AU Way 2 — All `1.20×` Value (Wide)** | AU Morning Open | 2026 YTD | 668 | 19.2% | **+125.35u** (+18.8% · 1/2 H) | **+145.05u** (+17.1% · **2/2 H**) |
| **🇳🇿 NZ Platinum** *(3+ Anchors · ≤ \$10)* | NZ Betfair SP (6%) | 2024–2026 | 406 | **27.8%** | **+159.75u** (+39.4% · -22.0u DD) | **+134.58u** (+31.6% · **-19.3u DD · 6/6 H**) |
| **🇳🇿 NZ Pro Core** *(≤ \$7.00)* | NZ Betfair SP (6%) | 2024–2026 | 1,212 | **28.1%** | **+170.48u** (+14.1% · 15 Outs) | **+180.15u** (+12.4% · 5/6 H) |
| **🇳🇿 NZ Full Volume** *(≤ \$10.00)* | NZ Betfair SP (6%) | 2024–2026 | 1,773 | 24.0% | **+348.81u** (+19.7% · **6/6 H**) | **+271.98u** (+15.2% · -54.3u DD · **6/6 H**) |

> [!NOTE]
> **2026 Bookmaker Bonus (BOB):** In 2026 real scratching-adjusted TAB data, taking **Best of the Best (BOB)** or shopping early bookmaker prices lifted AU Way 1 from `+12.8%` Open to **`+34.5%` BOB**, and lifted AU Way 2 TOP VALUE from `+30.6%` Open to **`+60.0%` BOB**. Even if you have restricted bookie accounts, **Morning Open** and **Betfair SP** remain strongly profitable on their own.

---

## 3. Staking Method — Level `1.00u` Flat vs `5 / Rated Price`

Peak Punting tracks **both** staking plans side-by-side on every tab of the Google Sheet and in every daily CSV. Both are profitable — they simply trade off **simplicity** vs **variance smoothing & total profit**.

### Plan A: Level Stake (`1.00u` Flat)
- **Formula:** Bet exactly **`1.00` unit** on every qualified selection regardless of odds.
- **Example at `\$100 / unit`:** A `\$2.50` chance gets `\$100`; a `\$5.00` chance gets `\$100`; a `\$9.00` NZ chance gets `\$100`.
- **Strengths:**
  - Dead simple — zero calculation errors, fastest 9:00 AM placement.
  - Slightly **higher POT %** and **more profit on longer-priced NZ Wide winners (`\$7–\$10`)** where level staking keeps full `1.00u` exposure on `\$8–\$15` winners.
  - Tightest drawdown on Tier 2 Pro (`-36.2u`).

### Plan B: `5 / Rated Price` Staking (Target-Collect `5u` Return)
- **Formula:**
  $$\text{Stake (units)} = \min\!\left(\frac{5.00}{\max(\text{Rated Price}, 1.02)},\; 3.00\right)$$
- **How it works:** You aim to collect **5.0 units gross** whenever a horse wins at its Rated Price, capped at **`3.00u` max stake** so heavy odds-on favourites (`< \$1.67`) never blow up a single race.

#### Quick Reference Stake Table (`5 / Rated Price`, Capped at `3.00u`)

| Rated Price (`Fair \$`) | Model Win % | `5 / Fair` Stake (u) | Stake @ `\$50/u` | Stake @ `\$100/u` | Stake @ `\$200/u` |
| :---: | :---: | :---: | :---: | :---: | :---: |
| **\$1.50** *(capped)* | 66.7% | **3.00u** | \$150 | \$300 | \$600 |
| **\$2.00** | 50.0% | **2.50u** | \$125 | \$250 | \$500 |
| **\$2.50** | 40.0% | **2.00u** | \$100 | \$200 | \$400 |
| **\$3.33** | 30.0% | **1.50u** | \$75 | \$150 | \$300 |
| **\$4.00** | 25.0% | **1.25u** | \$63 | \$125 | \$250 |
| **\$5.00** *(pivot)* | 20.0% | **1.00u** | \$50 | \$100 | \$200 |
| **\$6.00** | 16.7% | **0.83u** | \$42 | \$83 | \$166 |
| **\$7.00** | 14.3% | **0.71u** | \$36 | \$71 | \$142 |
| **\$8.50** *(NZ Wide)* | 11.8% | **0.59u** | \$30 | \$59 | \$118 |
| **\$10.00** *(NZ Wide)* | 10.0% | **0.50u** | \$25 | \$50 | \$100 |

- **Strengths of `5 / Rated Price`:**
  - **Higher total profit on shorter/core bets:** Lifts Tier 2 Pro from `+456.5u` → **`+509.6u` (+53u)**, Tier 1 Sniper from `+340.8u` → **`+363.7u`**, AU Way 1 from `+275.3u` → **`+301.4u`**, and AU Way 2 TOP VALUE from `+76.5u` → **`+96.3u`**.
  - **Cuts longshot variance dramatically:** On **NZ Wide Add-Ons (`\$7–\$10`)**, `5 / Rated Price` cuts Max Drawdown nearly in half (**`-28.4u` vs `-51.9u`** Flat) because roughies automatically get `~0.60u` stakes instead of `1.00u`.
  - **More consistent halves:** Lifts AU Way 2 to **`2/2` Halves Positive** and NZ Platinum to **`6/6` Halves Positive** with a tiny **`-19.3u` Max DD** over 3 full years!

> [!TIP]
> **Which Staking Plan Should You Choose?**
> - Choose **Level `1.00u` Flat** if you want the fastest 2-minute placement, simplest accounting, and maximum upside on longer-priced NZ winners.
> - Choose **`5 / Rated Price`** if you want **more total profit on AU + Tier 2 Pro**, smoother half-year consistency (`6/6` on NZ Plat, `2/2` on AU Way 2), and smaller stakes on `\$7–\$10` longshots.
> - **Never mix and match mid-week** — pick one plan, stick to it for at least 250–500 bets, and track both automatically in the Google Sheet.

---

## 4. Bankroll Sizing & Risk Management

Professional punting is won by **surviving normal variance** so the long-term edge compounds. Even a `+16%` to `+23%` POT model experiences **15–23 consecutive losers** and **-36u to -54u drawdowns** over 2–3 years.

### Recommended Starting Bankroll (Conservative vs Standard)
Always size your unit so that the **worst historical drawdown equals no more than 25%–40% of your dedicated betting bank**:

| Staking Plan & Tier | Historical Max DD | Recommended Bank Size (Units) | Unit Size on **\$2,500** Bank | Unit Size on **\$5,000** Bank | Unit Size on **\$10,000** Bank | Unit Size on **\$25,000** Bank |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Tier 1 Sniper** *(Flat or 5/Fair)* | `-41u` | **100u – 125u** | \$20 – \$25 | \$40 – \$50 | \$80 – \$100 | \$200 – \$250 |
| **Tier 2 Pro** *(Flat 1.00u)* | `-36u` | **100u – 125u** | \$20 – \$25 | \$40 – \$50 | \$80 – \$100 | \$200 – \$250 |
| **Tier 2 Pro** *(5 / Rated Price)* | `-44u` | **125u – 150u** | \$17 – \$20 | \$33 – \$40 | \$67 – \$80 | \$167 – \$200 |
| **Tier 3 Wide** *(Flat 1.00u)* | `-45u` | **125u – 150u** | \$17 – \$20 | \$33 – \$40 | \$67 – \$80 | \$167 – \$200 |
| **Tier 3 Wide** *(5 / Rated Price)* | `-53u` | **150u** | \$17 | \$33 | \$67 | \$167 |

### Safe Bankroll Scaling Protocol (Compounding Without Blowing Up)
1. **Set a fixed unit for the whole month** (or until your bank moves by `±25%`). Never adjust stakes race-by-race after a win or loss.
2. **Step-Up Rule:** Whenever your betting bank grows by **`+25%`** (e.g., `\$10,000` → `\$12,500`), step your unit size up proportionally (`\$80` → `\$100`).
3. **Step-Down Protection:** If you hit a **`-25%`** drawdown from peak, step your unit size down by `20%` (`\$100` → `\$80`) until you recover half the drawdown. This mathematically guarantees you can never go broke.
4. **Never chase losses** — the next horse doesn't know whether your last 5 bets won or lost.

---

## 5. Execution Rules — Australia vs New Zealand

Where you place the bet matters just as much as which horse you pick.

| Selection Type | Jurisdiction | Best Execution Channel | Price Requirement | Can I Set & Forget at 9AM? |
| :--- | :---: | :--- | :--- | :---: |
| **`★ 9AM LOCK` (Plat & Core)** | **Australia** | **BOB / Top Fluc**, Morning Fixed, or **Betfair SP** | **Any Price** (no overlay needed) | **YES — 100%** |
| **`★ 9AM VALUE 1.2x` & `🌊 WIDE 1.2x`** | **Australia** | **Morning Fixed Odds / BOB ONLY** | **Must be `≥ 1.20 × Rated Price`** | **YES — place at 9AM when triggered; skip if shortened below `1.20×`** |
| **`★ 9AM LOCK` & `🌊 NZ WIDE`** | **New Zealand** | **Betfair SP (6% Comm)** *(NEVER NZ Tote!)* | **Any Price** *(or optional auto SP Limit — see below)* | **YES — 100%** |

### New Zealand Betfair SP — Pure Set & Forget vs Optional SP Limit Orders
Because NZ Betfair SP is soft, **even deep underlays (`BSP < 0.85× Fair`) hit 33.8% SR and make `+7.8%` POT**. You have three 100% hands-free Betfair SP order styles at 9:00 AM:

1. **Pure Betfair SP Market Order (No Price Limit — Default):**
   - Highest strike rate (**24–28%**), shortest losing runs (**15–19 Max Outs**), and highest total profit (**+348.8u Full / +170.5u Pro / +159.8u Plat**).
2. **Betfair SP Limit Order at `≥ 0.80× Rated Price` *(Sanity Floor)*:**
   - Keeps `92%` of total profit (`+321.6u` Full, `+151.6u` Plat) while cutting extreme crunched underlays and dropping NZ Full Max DD from `-61.3u` to **`-43.6u`** (and lifting Platinum to **`+50.0%` POT**).
3. **Betfair SP Limit Order at `≥ 1.20× Rated Price` *(Max POT / Lowest DD)*:**
   - Betfair auto-cancels if SP settles below `1.20×` Fair. Drops strike rate to `16–19%` (longer outs), but surges to **`+40.2%` POT Full** (`-37.5u` DD) and **`+53.5%`–`+59.2%` POT Platinum** (`-15.0u` DD).

> [!WARNING]
> **NZ Liquidity & Tote Warning:**
> - **Never bet NZ on NZ Tote** (tote takeout crushes `+19.7%` BSP edge down to `+2.8%`).
> - On small midweek NZ country tracks, Betfair SP pools can be thin (`\$200–\$1,000`). If your stake is large enough to push the pool down, split between Betfair SP and early Fixed Odds (`Fixed ≥ Rated Price`).

---

## 6. Your 5-Minute Daily Workflow

```mermaid
flowchart LR
    S1["1. 9:00 AM AEDT\nOpen Email or\nMobile/Desktop Hub"] --> S2["2. Select Your Tier\nClick Sniper, Pro,\nor Wide on Back Dial"]
    S2 --> S3["3. Place AU 9AM LOCK\n& NZ Betfair SP\n(Set & Forget)"]
    S3 --> S4["4. Place AU 1.20x\nFixed Overlays NOW\n(Check >= Min 1.20x $)"]
    S4 --> S5["5. 11:30 / 13:30\nQuick Scratchings\nRefresh Check"]
    S5 --> S6["6. 20:30 / 23:30\nAuto Results Audit &\nGoogle Sheet Sync"]
```

### Step-by-Step Routine
1. **9:00 AM AEDT — Open Your Card:**
   - Check the **Morning Email** (Table 1 = Tier 1 Sniper & Tier 2 Pro; Table 2 = Tier 3 Wide Add-Ons) OR open the unified **Mobile / Desktop Dashboard** (`raceday_DD_mmm_YYYY_dashboard.html`) and tap **`★ Back Plays`**.
2. **Pick Your Tier Once:**
   - Click your chosen mode on the 3-Mode Dial (`🎯 Option A Sniper`, `★ Option B Pro` [default], or `🌊 Wide Full`).
   - Set the **Unit Slider (`\$ / u`)** to your bankroll unit size.
3. **Place AU `9AM LOCK` & NZ Plays (2 minutes):**
   - Every row badged **`★ 9AM LOCK · PLAT`**, **`★ 9AM LOCK`**, or **`🌊 NZ WIDE`** is ready to bet immediately.
   - Use **Level `1.00u`** or **`stake_5fair`** from the CSV/card. Place AU on BOB/Open/BSP; place NZ on **Betfair SP**.
4. **Place AU `1.20×` Value Overlays (1 minute):**
   - For **`★ 9AM VALUE 1.2x`** (Sniper/Pro) or **`🌊 WIDE 1.2x`** (Wide), confirm live bookmaker Fixed Odds are still **`≥ 1.20 × Rated Price`** (the dashboard shows a green **`BET`** line with the exact minimum price). If it has already firmed below `1.20×`, **pass — do not chase**.
5. **11:30 AM & 1:30 PM AEDT — Automated Scratchings Refresh:**
   - The daemon automatically pulls Racing Australia & NZ scratchings, recalculates Rated Prices for affected races, and sends updated packs if new plays emerge.
   - **Important:** If you already placed a 9:00 AM Fixed bet and a scratching occurs later, standard bookmaker deductions apply automatically (already accounted for honestly in all our 2026 backtests!). Never double-bet a horse you already backed at 9:00 AM.
6. **8:30 PM & 11:30 PM AEDT — Automated Nightly Settlement & Google Sheet Sync:**
   - The nightly daemon scrapes official results, TAB flucs, and Betfair SP, generates the **3-Mode Nightly Audit HTML**, and updates all **6 tabs + 5 charts** in your **Google Drive Results Sheet** (reachable in 1 click via the green **📊 Results Sheet** button on your Desktop & Mobile dashboards).

---

## 7. Using the Full Ratings Sheet (Beyond Automated Model Plays)

If you also use the **Racecards** tab for your own manual form study or exotics, follow these rules:
- **Green `rc-back` Highlight:** Marks qualified 3-Tier model plays.
- **Red `POISON` / `TRAPPED` Warnings:** Runners failing speedmap (`3W+` trapped), heavy-track duck, or poison-variable filters. Even if they look like a raw overlay on price, **do not back them** — these are the exact structural losers our audit proved destroy strike rate.
- **Medical / Late Stewards Flags (`🩺`):** Informational heads-up when a horse had a recent veterinary/stewards event — check yard/parade if betting manually, though the model's backtest already prices this in.
- **Pos Alpha (`α > 0`) & Time Order Tabs:** Useful for tracking races chronologically and identifying live overlays during the day, while keeping your core bankroll anchored strictly to your chosen 3-Tier staking plan.

---

## 8. Seven Golden Discipline Rules

1. **Pick ONE Tier (`Sniper`, `Pro`, or `Wide`) and ONE Staking Plan (`1.00u Flat` or `5 / Rated Price`)** — stick to it for at least 300 bets.
2. **Never double-bet overlapping signals** — if a horse is both `9AM LOCK` and `1.20× VALUE`, it is **ONE bet** (`1.00u` or `5 / Fair`), never two.
3. **Never chase late AU Exchange drifters** — AU `1.20×` overlays are Morning Fixed / BOB ONLY.
4. **Never bet NZ on NZ Tote** — always use Betfair SP (6% commission).
5. **Respect losing runs** — a 15–22 bet losing streak is mathematically normal at a 24%–31% strike rate. Never increase stakes to "get even."
6. **Never override the loser guardrails** — skipped favourites (`Prev Beaten Fav`, `2YO`, `Off-Peak ≥ 5pts`, `L2M ≥ 5.0L`, `NZ FS ≥ 15`, `NZ L200_rk ≥ 6`) are skipped because they systematically lose money long-term.
7. **Judge performance by 100+ bet blocks & Half-Years, not single afternoons** — open the **📊 Results Sheet** weekly to track real cumulative P&L, POT %, and Drawdown against historical expectations.
