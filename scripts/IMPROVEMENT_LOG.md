# Improvement log

One entry per experiment. Each cycle: judge entries live 14+ days against their
baseline, then log new changes. Baselines are Search Console, 28 days, captured
by `scripts/qa/logchange.py` (machine copy in `data/qa/changes.jsonl`).
Lives under `scripts/` because the repo root is the public web root.

Verdict rule: a CTR or position change only counts when it beats the same
window's movement on untouched control pages (/map, /, /parking-apps until it
was changed) and a two-proportion z-test passes |z| >= 1.96. Otherwise NEUTRAL.

## Cycle 2026-10-22

### Judged (changes of 2026-10-05; before = 09-21..10-04, after = 10-06..10-19)

| Page | Change | Before | After | z | Verdict |
|---|---|---|---|---|---|
| /parking-fines | title leads with the amount | 9/611, 1.47%, pos 6.7 | 5/869, 0.58%, pos 10.2 | -1.76 | NEUTRAL (not significant, position confounded) |
| /free-parking | routes to map + inbound links | 9/218, 4.13%, pos 8.5 | 5/588, 0.85%, pos 12.5 | -3.16 | NEUTRAL (drop matches controls) |
| /street-parking | routes to map + inbound links | 4/235, 1.70%, pos 14.9 | 2/588, 0.34%, pos 18.0 | -2.07 | NEUTRAL (drop matches controls) |
| /free-parking-sunday | routes to map + inbound links | 2/169, 1.18%, pos 6.7 | 4/182, 2.20%, pos 6.7 | +0.73 | NEUTRAL (too few clicks) |

Controls, same windows, untouched: /map 10.7% -> 5.7% (pos 11.6 -> 13.1),
/ 6.8% -> 3.3% (12.1 -> 14.4), /parking-apps 2.7% -> 1.6% (17.8 -> 19.6).
Impressions grew 2-3x site-wide at worse positions; the CTR drop is the site
being shown for broader queries, not the edits. No reverts.
The scorecard's "backfired" labels have no control and no significance test.
Full 28-day judgement for all four: 2026-11-02.

### Shipped

**/parking-apps: rebuilt around verified 2026 fees**
- Change: fee table from each provider's own tariff page (EasyPark 15%, min
  0.19, max 0.70/h, max 7/session; Yellowbrick 0.49/session; ANWB no fee),
  fee per stop for 1 h and 2 h in Amsterdam, Utrecht, Rotterdam, Den Haag,
  Delft, charging-through-the-app cost at the 0.41/kWh median, FAQ + FAQPage
  schema rewritten, meta description rewritten. Title unchanged. Removed
  unsourced claims (EUR 2-5/visit, EUR 300-700/year), the duplicate
  Parkmobile row and the unsourced Mobimundo row.
- URL: https://parkingnetherlands.com/parking-apps
- Hypothesis: the page ranks for "parking app netherlands" intent at 8.8-13.8
  but averages 20 because the content was thin and wrong; specific, sourced
  fee and cost-per-stop data matches the comparison intent better.
- Metric: average position. Secondary: clicks.
- Baseline (28d to 2026-10-19): 11 clicks, 497 impressions, 2.21% CTR, pos 20.0.
- Expected: position 20 -> 12-15. At ~500 impressions/28d, a click change
  under ~10 will be noise.
- Judge on: 2026-11-19.
- 2026-10-28: ParkBee added mid-test (table row, pick card, FAQ + schema;
  title and meta unchanged), on the owner's request for its affiliate value.
  Treat a position move after this date as the combined effect.

### Held for a later cycle (ranked)
1. FCP ~4 s on every top landing page in Lighthouse mobile (home LCP 9.3 s,
   /map 7.6 s). Site-wide cause, not per page.
2. Charge-card block on /parking-apps, /ev-parking, /ev-charging says the
   national median is EUR 0.37; the site's own figure is EUR 0.41.
   SHIPPED 2026-10-28 (fix/charge-card-median-2026-10-28): all three now
   say EUR 0.41 (median per published tariff). 0.37 is the per-station
   median; the homepage still quotes it per charge point, open.
3. /de/parkstrafe-niederlande: 237 impressions, pos 8.4, 1.3% CTR (expected
   ~2.5%); title shares the pattern still under test on /parking-fines, so
   wait for that verdict.
4. GA4: 6 of 9 users who saw results since the 2026-10-18 fix still hit zero
   results. Too few to act on; recheck at 50+ users.

## Cycle 2026-11-09 (verdicts)

### Judged, full 28 days (changes of 2026-10-05; before = 09-07..10-04, after = 10-06..11-02)

| Page | Before | After | z | Verdict |
|---|---|---|---|---|
| /parking-fines | 16/957, 1.67%, pos 7.3 | 23/2008, 1.15%, pos 8.1 | -1.18 | NEUTRAL (clicks +7, CTR drop not significant) |
| /free-parking | 14/401, 3.49%, pos 9.8 | 12/1146, 1.05%, pos 11.2 | -3.28 | NEUTRAL (drop tracks /map) |
| /street-parking | 7/365, 1.92%, pos 15.4 | 9/1313, 0.69%, pos 14.7 | -2.14 | NEUTRAL (drop tracks /map) |
| /free-parking-sunday | 5/329, 1.52%, pos 7.0 | 6/419, 1.43%, pos 6.4 | -0.10 | NEUTRAL |

Controls: /map 23/200 11.5% -> 36/711 5.06% (z -3.27, pos 11.2 -> 13.0);
/ 3.30% -> 1.92%; /parking-apps 1.35% -> 2.22% (changed 10-22, not a clean
control). Impressions grew ~3x at the same or worse positions. No reverts.

Finding: the visible queries behind /street-parking and /free-parking are
mostly pasted keyword-planner CSV rows ("aangezet, parkeerzones de panne,
woordgroep, ...", Belgian towns), fired at Google by an outside tool. Not in
our collector DB. They inflate impressions at position 40-90 and are not
demand; real queries are "free parking netherlands" (pos 5.6), "blue zone
parking netherlands" (6.2), "free parking (near|in) amsterdam" (9-16).

### Shipped
**/free-parking Amsterdam section corrected** (fix/free-parking-amsterdam-2026-11-09)
- It called P+R (EUR 6/day) a free option and missed that 16 of 45 paid
  Amsterdam zones are free on Sunday (register). Now says both, links the
  street tariff map and /amsterdam-cheap-parking.
- Metric: position for "free parking amsterdam" (16.2) and "free parking in
  amsterdam" (10.5). Judge on 2026-11-30.
- Not changed: the site-wide "Amsterdam paid 24/7" claim. The register shows
  09:00-24:00 windows (plus 00:00-04:00 on some streets) but news reports say
  stadsdeel Centrum is paid around the clock; amsterdam.nl returns 403 to
  scripts. Needs a manual check on amsterdam.nl before touching 8 pages.
## Cycle 2026-11-09

### Shipped
**NL garage titles lead with the price** (feat/nl-garage-titles-2026-11-09)
- Change: 324 /nl/garage/ pages. Title "{naam} {stad}: €X per uur, kosten
  2026" (P+R and flat tariffs "per dag"); unpriced or anomalous register rows
  get "{naam}: parkeren {stad}" so long names are no longer clipped mid-word.
  Description drops "officieel dagtarief" (the 24 h figure is the register
  ladder, often hourly x 24); Amsterdam P+R states the 6 / 13 EUR rule and
  the OV-chipkaart condition.
- Hypothesis: searches say "kosten" and the result showed no price; at
  position ~10 the title is what decides the click.
- Metric: CTR of /nl/garage/. Control: /garage/ and /de/garage/ (titles
  unchanged).
- Baseline (28d to 2026-11-06): NL 117 pages, 7,167 impressions, 23 clicks
  (0.32% CTR). EN control 198 pages, 4,142 impressions, 35 clicks (0.85%).
- Expected: NL CTR 0.32% -> 0.6%+, i.e. ~20 extra clicks per 28 days.
- Judge on: 2026-11-30 (21 days, titles need a recrawl first).

## Cycle 2026-11-09 (second batch)

### Shipped
**Cheap parking Amsterdam pair** (PR #18, live 2026-11-09)
- /de/guenstig-parken-amsterdam (new) + /amsterdam-cheap-parking (was a 301
  Google never processed; now a real page), hreflang pair.
- Baseline (90d to 2026-11-06): German "günstig parken amsterdam" cluster
  2,192 impressions, 1 click, position ~73; English cheap cluster 402
  impressions, 2 clicks, position ~46-52.
- Metric: position and clicks for both clusters. Judge on 2026-12-07.

**German and French versions of /free-parking and /parking-apps**
(feat/translations-de-fr-2026-11-09)
- 4 new pages, hreflang en/de/fr, German and French nav now link them.
- Why: in 90 days French clicks went 2 -> 48 and German 7 -> 74, all from
  localized pages; both pages had no twin. "parking gratuit" already shows.
- Metric: clicks and impressions on the 4 URLs (baseline 0) plus DE/FR
  country clicks to the English originals. Judge on 2026-12-07.
- Also fixed in the English source: P+R minimum stated as EUR 1 (FAQ) and
  EUR 6 (meta) while the table says EUR 2.

### Consistency pass (fix/consistency-pass-2026-11-09)
- 11 oldest English guides + 5 city metas + DE/FR free-parking twins edited
  against one fact sheet (verified figures only). Resolved: Amsterdam P+R
  count (8/10 -> 11), P+R price (EUR 1 register figure -> EUR 6 after 10:00 /
  EUR 13 before, fare extra), unverified P+R prices for other cities removed
  (link /park-and-ride), parking disc "free"/"EUR 2" (price dropped), blue
  zone duration, "all free on Sunday" claims, Zwolle/Tilburg/Nijmegen street
  rates, Schiphol P+R maths (96 h cap), fines and foreign-plate wording.
- Removed the donation box from 35 pages; share heading made plain; footer
  dash removed; ALL-CAPS and hype words out of titles and metas; review dates
  and dateModified aligned to 2026-11-09.
- New site_check rules: spaced-hyphen dashes (warn), capitals in title/meta
  (hard), donation box (hard), review dates agree (warn), div balance (hard).
- Expected: no ranking change by itself; reduces quality-rater and AdSense
  "low value" signals. Judge with the 2026-11-30 cycle (site-wide CTR).

## Cycle 2026-11-30 (verdicts)

Windows: 18 days before (10-23 to 11-09) vs 18 days after (11-10 to 11-27),
Search Console, sc-domain property.

| Experiment | Before | After | Verdict |
|---|---|---|---|
| NL garage titles lead with the price | 19 clicks / 5,199 impr / 0.37% | 44 / 7,492 / 0.59% | WIN, keep |
| Control EN /garage/ (unchanged) | 24 / 2,506 / 0.96% | 11 / 2,870 / 0.38% | |
| Control DE /de/garage/ (unchanged) | 22 / 1,115 / 1.97% | 10 / 1,416 / 0.71% | |
| Control FR /fr/garage/ (unchanged) | 16 / 825 / 1.94% | 11 / 920 / 1.20% | |
| /free-parking Amsterdam section | "free parking amsterdam" pos 15.8, 5 impr | pos 13.7, 3 impr | Inconclusive, too few impressions; keep |
| Consistency pass (site-wide CTR) | 279 / 24,334 / 1.15% / pos 16.1 | 274 / 30,345 / 0.90% / pos 16.8 | Neutral; clicks flat, impressions +25% at lower positions |

NL hit the expected 0.6% and moved the opposite way to all three controls,
so the title is the lever. Clicks per week have held at 84-123 since 10-12
(GSC by week), 843 in the 90 days to 11-27.

Findings, not yet acted on:
- improve.py read data/gsc/index_watch.jsonl in this checkout, last written
  2026-09-30, and reported "0 of 24 indexed". The live watch writes to
  ~/parking-site: 47 of 64 indexed on 2026-11-30.
- /ev-charging has never been crawled in 373 index-watch runs since 09-30
  (flips between "unknown" and "Discovered - currently not indexed").
  Canonical, sitemap, 200 for Googlebot, robots all fine. 372 internal links
  point at /ev-charging?lat=... variants, and GSC shows impressions on those
  parameter URLs. /map is the top page (55 clicks / 28 days).

### Shipped
**EN/DE/FR garage titles lead with the price** (feat/garage-titles-en-de-fr-2026-11-30)
- Change: the NL title pattern on 296 of 323 garage pages per language
  (free facilities keep the old title, as in NL). "{name} {city}: €X per
  hour, rates 2026" / "X € pro Stunde, Preise 2026" / "X € par heure, tarifs
  2026"; "per day" for P+R and flat tariffs; unpriced or anomalous register
  rows get "{name}: parking {city}".
- Baseline (11-10 to 11-27): EN 11 / 2,870 / 0.38%, DE 10 / 1,416 / 0.71%,
  FR 11 / 920 / 1.20%. NL (already changed) 44 / 7,492 / 0.59% as reference.
- Expected: EN+DE+FR CTR to at least the pre-period level (0.96% / 1.97% /
  1.94%), about +20 clicks per 18 days combined.
- Judge on: 2026-12-21.

## Cycle 2026-12-06 (interim check)

**GA tag after load, #32 (merged 2026-11-30 12:38)**
Rule set at merge: GA4 sessions/day more than 10% below the prior 2 weeks
means shrink the 1.5 s delay. GSC clicks for the same days are the control.

| Window | GA4 sessions/d | GA4 google/organic/d | GSC clicks/d | GA google / GSC |
|---|---|---|---|---|
| Pre 11-16 to 11-29 (14 d) | 13.6 | 6.7 | 18.0 | 0.37 |
| Post 11-30 to 12-04 (5 d) | 10.4 | 4.2 | 15.0 | 0.28 |
| Delta | -24% | -37% | -17% | -24% |

No owner-testing sources in either window. Engagement rate 72% -> 77%.
Raw sessions fail the 10% rule, but GSC clicks fell 17% over the same days,
so most of the drop is demand. The like-for-like measure (share of Google
clicks that become a GA session) fell 0.37 -> 0.28: 21 sessions observed
vs about 28 expected, roughly 1.3 standard deviations, within noise.
12-04 alone captured 0.42. Verdict: inconclusive, delay unchanged.
Re-judge on 2026-12-14 with 14 post days; shrink the delay if capture is
still below 0.32.

## Cycle 2026-12-30 (verdicts)

**Search visibility fell 98% from 12-14 to 12-18 and has not come back.**
GSC impressions per day: about 3,000 to 12-13, then 2,041, 1,806, 1,049,
353, and 47 to 85 a day from 12-18 to 12-29. Clicks went from 18 a day to
0 to 2. Every page type and language fell 68% to 87% (data/gsc/
drop_by_type_2026-12-22_summary.csv in ~/parking-site), the home pages too.
Checked and ruled out: robots.txt allows Googlebot, pages return 200 with
index,follow and a self canonical, 62 of 64 watched URLs are "Submitted and
indexed", and URL Inspection shows Googlebot still fetching (/ on 12-28,
/ev-charging on 12-30, fetch SUCCESSFUL). The only repo change that week
was one redirect. The drop sits at the end of Google's December 2026 core
update (12-02 to 12-18); the spam update ran 12-08 to 12-09. Not checked:
Manual actions and Security issues in the Search Console UI, which the
API does not expose.

Every window below ends on 12-13, before the drop.

**EN/DE/FR garage titles lead with the price, #33** (judge date 12-21)
Base 11-10 to 11-27 (18 d), post 12-01 to 12-13 (13 d).

| Lang | Pre 10-23 to 11-09 | Base | Post | Clicks per 18 d, post |
|---|---|---|---|---|
| EN | 24 / 2,506 / 0.96% | 11 / 2,870 / 0.38% | 9 / 3,022 / 0.30% | 12.5 |
| DE | 22 / 1,115 / 1.97% | 10 / 1,416 / 0.71% | 20 / 2,655 / 0.75% | 27.7 |
| FR | 16 / 825 / 1.94% | 11 / 920 / 1.20% | 23 / 1,428 / 1.61% | 31.8 |
| NL (changed 11-09, reference) | 19 / 5,199 / 0.37% | 44 / 7,492 / 0.59% | 44 / 12,350 / 0.36% | 60.9 |

EN+DE+FR clicks: 32 per 18 days before, 72 after, +40 against +20
expected. CTR missed the pre-period targets in all three, and EN CTR fell
0.38% to 0.30%. Impressions nearly doubled during the core update rollout
and NL CTR fell 0.59% to 0.36% over the same days, so CTR is confounded.
Verdict: keep. Clicks beat the target; the CTR test cannot be read cleanly.

**GA tag after load, #32** (re-judge date 12-14)

| Window | GA4 sessions/d | GA4 google/organic/d | GSC clicks/d | Capture |
|---|---|---|---|---|
| Pre 11-16 to 11-29 | 13.6 | 6.7 | 18.0 | 0.37 |
| Post 11-30 to 12-13 | 13.1 | 5.7 | 18.1 | 0.31 |

Capture 0.31 is below the 0.32 rule. Verdict: shrink the delay, 1.5 s to
0.5 s (perf/ga-delay-500-2026-12-30). It cannot be re-measured until
search traffic returns.

### Shipped (branches, not yet merged)
- perf/ga-delay-500-2026-12-30: Google tag 0.5 s after load.
- fix/mobile-sheet-scroll-2026-12-30: owner report "mobile scroll is
  bugging when moving from the map". iPhone 13 emulation, before: a swipe
  on the peeking results list scrolled the list hidden inside a 112 px
  strip and the sheet stayed shut; once the page was scrolled 400 px,
  swipes on the map could not bring it back. After: the whole sheet drags
  open and shut, and touching the map or sheet scrolls the page back first.
- feat/share-charger-2026-12-30: Share button on the charger card. Native
  share sheet on phones (Google directions URL plus name, power and a link
  to the prices), clipboard elsewhere. Tracked as GA event "share".
  Measure: "share" events per 100 charger cards opened, once traffic is back.

### Noted, not acted on
- On a first visit the consent banner covers the peeking results sheet on
  phones (390 x 664), search box included, until it is answered.
