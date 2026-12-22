#!/usr/bin/env python3
"""Offline site checks: one check per fault we have actually shipped.

Every time a fault reaches the live site (or nearly does), add a check here
that would have caught it, with the date and what happened. The daily run
calls this before the commit; a HARD finding blocks the publish, a WARN is
logged only.

    python3 scripts/qa/site_check.py            # all checks, exit 1 on HARD
    python3 scripts/qa/site_check.py --list     # what is checked and why

Reads the working tree only: no network, runs in a second or two.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SITE = "https://parkingnetherlands.com"
NOINDEX = re.compile(r'<meta[^>]+name="robots"[^>]+noindex', re.I)
# Pages that are noindex on purpose. Anything else carrying the tag is a fault.
NOINDEX_OK = {"404.html", "offline.html", "privacy.html", "embed/charging.html",
              "outreach/medium-source.html"}
SKIP_DIRS = {"scripts", "node_modules", ".git"}

CHECKS = []


def check(found, why):
    """Register a check with the date the fault was found and what it did."""
    def wrap(fn):
        CHECKS.append((fn, found, why))
        return fn
    return wrap


def pages():
    for p in ROOT.rglob("*.html"):
        if not SKIP_DIRS.intersection(p.relative_to(ROOT).parts):
            yield p


def url_to_file(u):
    path = u[len(SITE):].strip("/")
    if not path:
        return ROOT / "index.html"
    for cand in (ROOT / f"{path}.html", ROOT / path / "index.html", ROOT / path):
        if cand.is_file():
            return cand
    return None


def sitemap_urls():
    return re.findall(r"<loc>([^<]+)</loc>", (ROOT / "sitemap.xml").read_text("utf-8"))


@check("2026-11-09", "/offline (noindex) was in sitemap.xml; Search Console emailed "
       "'Excluded by noindex'")
def sitemap_noindex():
    out = []
    for u in sitemap_urls():
        f = url_to_file(u)
        if f and NOINDEX.search(f.read_text("utf-8", "ignore")[:4000]):
            out.append(("HARD", u, "in sitemap but the page is noindex"))
    return out


@check("2026-11-09", "a page turning noindex by accident drops out of Google silently")
def unexpected_noindex():
    out = []
    for p in pages():
        rel = p.relative_to(ROOT).as_posix()
        if rel not in NOINDEX_OK and NOINDEX.search(p.read_text("utf-8", "ignore")[:4000]):
            out.append(("HARD", rel, "noindex tag on a page not in the noindex allowlist"))
    return out


@check("2026-11-09", "a sitemap URL with no page behind it is a submitted 404")
def sitemap_missing_file():
    redirects = (ROOT / "_redirects").read_text("utf-8") if (ROOT / "_redirects").exists() else ""
    sources = {line.split()[0].rstrip("/") for line in redirects.splitlines()
               if line.strip() and not line.startswith("#")}
    out = []
    for u in sitemap_urls():
        if url_to_file(u) is None:
            path = "/" + u[len(SITE):].strip("/")
            kind = "redirects elsewhere" if path.rstrip("/") in sources else "has no file"
            out.append(("HARD", u, f"in sitemap but {kind}"))
    return out


@check("2026-11-09", "the map priced a 2 hour stop by default and drivers read the total "
       "as the hourly price (Overamstel, 2026-10-28)")
def default_stop_one_hour():
    out = []
    for f in ("ev-map.js", "ev.js"):
        src = (ROOT / f).read_text("utf-8")
        if "7200000" in src:
            out.append(("HARD", f, "a 2 hour (7200000 ms) default stop is back"))
    for f in ("index.html", "search.html", "ev-charging.html", "embed/charging.html"):
        if "a 2 h stop" in (ROOT / f).read_text("utf-8"):
            out.append(("HARD", f, "page text still says the estimate assumes a 2 h stop"))
    return out


@check("2026-10-18", "a JS fix shipped without a version bump never reached returning "
       "visitors (cached ?v=)")
def asset_versions_agree():
    out = []
    for asset in ("ev-map.js", "ev-map.css", "site.css"):
        seen = {}
        for p in pages():
            for v in re.findall(r"/" + re.escape(asset) + r"\?v=([0-9a-z]+)", p.read_text("utf-8", "ignore")):
                seen.setdefault(v, []).append(p.relative_to(ROOT).as_posix())
        if len(seen) > 1:
            parts = ", ".join(f"v={v} on {len(fs)} pages (e.g. {fs[0]})" for v, fs in seen.items())
            out.append(("WARN", asset, f"pages load different versions: {parts}"))
    return out


@check("2026-11-09", "the daily commit carried a model co-author line; no model "
       "attribution in commits")
def no_model_attribution():
    out = []
    for f in (ROOT / "scripts").rglob("*.sh"):
        if re.search(r"Co-Authored-By:\s*Claude", f.read_text("utf-8", "ignore"), re.I):
            out.append(("HARD", f.relative_to(ROOT).as_posix(), "writes a model co-author line into commits"))
    return out


@check("2026-11-09", "NL garage descriptions were cut mid-phrase ('... in het nationaal.') "
       "by the length fitter")
def descriptions_complete():
    out = []
    for p in pages():
        m = re.search(r'<meta name="description" content="([^"]*)"', p.read_text("utf-8", "ignore")[:6000])
        if m and m.group(1) and not re.search(r'[.!?)\d€%]$', m.group(1).strip()):
            out.append(("WARN", p.relative_to(ROOT).as_posix(), f"description ends mid-phrase: ...{m.group(1)[-40:]}"))
    return out


def _visible(p):
    import html as _h
    s = p.read_text("utf-8", "ignore")
    body = re.sub(r"<script.*?</script>|<style.*?</style>|<nav\b.*?</nav>|<footer\b.*?</footer>", "", s, flags=re.S)
    return s, _h.unescape(re.sub(r"<[^>]+>", " ", body))


@check("2026-11-09", "old guides used ' - ' as a dash (208 on 11 pages), the same "
       "machine-written tell as an em dash")
def no_spaced_hyphen_dashes():
    hits = []
    for p in pages():
        if p.name == "404.html" or "embed" in p.parts:
            continue
        n = len(re.findall(r"[A-Za-zÀ-ÿ\)] - [A-Za-zÀ-ÿ\(€]", _visible(p)[1]))
        if n:
            hits.append((n, p.relative_to(ROOT).as_posix()))
    hits.sort(reverse=True)
    return [("WARN", f"{len(hits)} pages", "spaced hyphen used as a dash, most on: " +
             ", ".join(f"{f} ({n})" for n, f in hits[:5]))] if hits else []


@check("2026-11-09", "meta descriptions shouted ('most cities FREE on Sundays'), a "
       "low-quality signal next to an AdSense 'low value content' rejection")
def no_shouting_in_meta():
    loud_words = {"FREE", "NOT", "NO", "ONLY", "BEST", "NEVER", "ALWAYS", "SAVE", "CHEAP", "NEW", "MUST",
                  "HUGE", "WARNING", "STOP", "AVOID", "GRATIS", "KOSTENLOS", "GRATUIT"}
    out = []
    for p in pages():
        s = p.read_text("utf-8", "ignore")[:6000]
        for tag in re.findall(r'<title>([^<]*)</title>|name="description" content="([^"]*)"', s):
            loud = [w for w in re.findall(r"\b[A-Z]{2,}\b", " ".join(tag)) if w in loud_words]
            if loud:
                out.append(("HARD", p.relative_to(ROOT).as_posix(), f"capitals used for emphasis in title/meta: {loud[:3]}"))
                break
    return out


@check("2026-11-09", "a donation box ('Did we save you money?' + PayPal QR) read as a hobby "
       "blog; removed from 35 pages")
def no_donation_box():
    return [("HARD", p.relative_to(ROOT).as_posix(), "donation box is back")
            for p in pages() if "Did we save you money" in p.read_text("utf-8", "ignore")]


@check("2026-11-09", "pages said 'Last reviewed 9 September 2026' while JSON-LD "
       "dateModified said 2026-06-19")
def review_dates_agree():
    from datetime import datetime
    out = []
    for p in pages():
        s, t = _visible(p)
        dm = re.search(r'"dateModified":\s*"(\d{4}-\d{2}-\d{2})', s)
        vis = re.search(r"[Ll]ast (?:reviewed|checked|updated)[^0-9]{0,20}(\d{1,2} [A-Z][a-z]+ 20\d\d)", t)
        if not (dm and vis):
            continue
        try:
            v = datetime.strptime(vis.group(1), "%d %B %Y").date().isoformat()
        except ValueError:
            continue
        if v != dm.group(1):
            out.append(("WARN", p.relative_to(ROOT).as_posix(), f"visible {v} vs dateModified {dm.group(1)}"))
    return out


@check("2026-11-09", "removing the donation box left an unclosed <div> on 34 pages; the "
       "layout below it nested wrongly")
def divs_balanced():
    out = []
    for p in pages():
        s = re.sub(r"<script.*?</script>|<!--.*?-->", "", p.read_text("utf-8", "ignore"), flags=re.S)
        d = len(re.findall(r"<div\b", s)) - len(re.findall(r"</div>", s))
        if d:
            out.append(("HARD", p.relative_to(ROOT).as_posix(), f"{d:+d} unclosed <div>" if d > 0 else f"{-d} extra </div>"))
    return out


def _age_days(stamp):
    from datetime import datetime, timezone
    return (datetime.now(timezone.utc) - datetime.fromisoformat(stamp)).total_seconds() / 86400


@check("2026-11-09", "charging tariffs were never refreshed after 2026-09-28: every map "
       "price was six weeks old (no job called 'evlayer.cli tariffs')")
def ev_data_fresh():
    import json
    meta = json.loads((ROOT / "ev-data" / "meta.json").read_text("utf-8"))
    out = []
    for key, limit in (("generated", 2), ("locations_fetched", 2), ("tariffs_fetched", 3)):
        if key not in meta:
            continue   # older exports carry only "generated"
        if not meta[key]:
            out.append(("WARN", f"ev-data {key}", "never fetched"))
        elif _age_days(meta[key]) > limit:
            out.append(("WARN", f"ev-data {key}", f"{_age_days(meta[key]):.0f} days old (limit {limit})"))
    return out


@check("2026-11-09", "TotalEnergies dropped from 8,926 to 14 stations in the NDW feed "
       "on 2026-11-08; nothing noticed")
def operator_vanished():
    import json
    ops = json.loads((ROOT / "ev-data" / "meta.json").read_text("utf-8")).get("operators") or {}
    return [("WARN", name or "(no operator)", f"only {live:,} of {total:,} stations in the feed in the last 2 days")
            for name, (live, total) in ops.items() if live < total * 0.5]


@check("2026-11-23", "a chrome rebuild re-dated 1,434 of 1,476 sitemap URLs to 2026-11-09; "
       "/ev-charging and /about stayed uncrawled for eight weeks")
def lastmod_pileup():
    from collections import Counter
    dates = Counter(re.findall(r"<lastmod>([0-9-]{10})", (ROOT / "sitemap.xml").read_text("utf-8")))
    if not dates:
        return []
    day, n = dates.most_common(1)[0]
    total = sum(dates.values())
    # WARN, not HARD: a real site-wide content change can do this once.
    # 0.9 because real content dates already pile up (992 of 1,476 on 2026-10-19)
    return [("WARN", day, f"{n:,} of {total:,} sitemap URLs share this lastmod; "
             "check scripts/seo/content_dates.py is dating content, not files")] if n > total * 0.9 else []


@check("2026-12-06", "cards read '87 of 3 charge points reported out of order' on 1,976 "
       "stations: down_now counted joined rows, not charge points")
def down_within_points():
    import json
    bad = n = 0
    for f in (ROOT / "ev-data" / "cells").glob("*.json"):
        for st in json.loads(f.read_text("utf-8")):
            n += 1
            if st[10] and st[6] and st[10] > st[6]:   # 6 points, 10 points down now
                bad += 1
    return [("WARN", f"{bad:,} of {n:,} stations", "more charge points down than the station has; "
             "check COUNT(DISTINCT e.evse_id) in evlayer/seo/mapdata.py")] if bad else []


@check("2026-09-28", "em dashes read as machine-written; removed site-wide, must not return")
def no_em_dashes():
    hits = [p.relative_to(ROOT).as_posix() for p in pages() if "—" in p.read_text("utf-8", "ignore")]
    return [("WARN", f"{len(hits)} pages", f"em dash found, e.g. {', '.join(hits[:3])}")] if hits else []


@check("2026-12-08", "city pages in NL/DE/FR showed zone ranges as '1,00 €-1.80/Std.' "
       "(first amount localised, second left in English format) on 24 pages")
def localised_price_ranges():
    # WARN, not HARD: a formatting slip must not stop the daily data publish.
    bad = re.compile(r"\d,\d+(?:\u00a0€)?-\d+\.\d|\u00a0€-\d")
    out = []
    for lang in ("nl", "de", "fr"):
        for p in (ROOT / lang).glob("*.html"):
            m = bad.search(p.read_text("utf-8", "ignore"))
            if m:
                out.append(("WARN", p.relative_to(ROOT).as_posix(), f"mixed-format price range: {m.group(0)!r}"))
    return out


@check("2026-12-22", "1,292 garage pages said 'Page updated <today>' every day while their data "
       "was the 2026-10-05 register snapshot (suspected factor in the 2026-12-14..18 Google drop)")
def no_run_date_stamp():
    # WARN, not HARD: a wording slip must not stop the daily data publish.
    stamp = re.compile(r"(?:Page updated|Pagina bijgewerkt|Seite aktualisiert|Page mise à jour) \d{4}-\d{2}-\d{2}")
    hits = [p.relative_to(ROOT).as_posix() for d in ("garage", "nl/garage", "de/garage", "fr/garage")
            for p in (ROOT / d).glob("*.html") if stamp.search(p.read_text("utf-8", "ignore"))]
    return [("WARN", f"{len(hits)} garage pages", f"run-date stamp is back, e.g. {', '.join(hits[:3])}")] if hits else []

def main():
    if "--list" in sys.argv:
        for fn, found, why in CHECKS:
            print(f"{fn.__name__:<24} {found}  {why}")
        return 0
    hard = 0
    for fn, found, why in CHECKS:
        res = fn()
        status = "ok" if not res else ("FAIL" if any(s == "HARD" for s, _, _ in res) else "warn")
        print(f"{status:<4} {fn.__name__} ({len(res)})")
        for sev, where, msg in res[:15]:
            print(f"     {sev} {where}: {msg}")
        if len(res) > 15:
            print(f"     ... {len(res) - 15} more")
        hard += sum(1 for s, _, _ in res if s == "HARD")
    print(f"site_check: {hard} hard finding(s)")
    return 1 if hard else 0


if __name__ == "__main__":
    sys.exit(main())
