#!/usr/bin/env python3
"""Freeze the list of garage pages that build_garages.py marks noindex.

Rule: a garage page, in any language, with no Search Console click in the 90
days to 2026-12-13, the last day before the December 2026 core update cut
impressions by 98%. Measured that window: 1,127 of 1,292 garage pages had no
click and the 165 that did brought 302 clicks; 114 guide, city and map pages
brought 730. The test is whether the site recovers at the next core update
once Google judges it on the pages people use. Pages stay live and linked
(noindex, follow); deleting data/seo/noindex_garages.json and rebuilding
undoes it.

The window is fixed so a rerun writes the same list:

  GSC_SA_KEY=~/.secrets/parkingnetherlands-gsc.json \
    python3 scripts/seo/noindex_garages.py
"""
import json, os, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts/gsc_agent"))
from gsc_weekly import get_service  # noqa: E402

PROP = os.environ.get("GSC_PROPERTY", "sc-domain:parkingnetherlands.com")
START, END = "2026-09-15", "2026-12-13"
OUT = ROOT / "data/seo/noindex_garages.json"


def main():
    os.environ.setdefault("GSC_SA_KEY", os.path.expanduser("~/.secrets/parkingnetherlands-gsc.json"))
    rows = get_service().searchanalytics().query(siteUrl=PROP, body={
        "startDate": START, "endDate": END, "dimensions": ["page"], "rowLimit": 25000,
    }).execute().get("rows", [])
    clicked = {r["keys"][0].split(".com", 1)[-1].rstrip("/") for r in rows if r["clicks"] > 0}
    pages = []
    for p in sorted(ROOT.glob("**/garage/*.html")):
        rel = "/" + p.relative_to(ROOT).as_posix()[:-5]
        if p.name == "index.html" or "/scripts/" in rel or rel.startswith("/node_modules"):
            continue
        if rel not in clicked:
            pages.append(rel)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({
        "rule": "garage page with 0 GSC clicks", "window": [START, END],
        "count": len(pages), "paths": pages}, indent=1) + "\n")
    print(f"{len(pages)} garage pages with no click {START} to {END} -> {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
