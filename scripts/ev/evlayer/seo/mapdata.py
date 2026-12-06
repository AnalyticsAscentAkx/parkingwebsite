"""Static data export for the charger map.

80k chargers is roughly 6 MB of JSON, far too much to embed or to fetch in one
go. The export is therefore split two ways:

  cities.json          one row per town, for the zoomed-out view and search
  cells/{x}_{y}.json   a 0.1 degree grid, fetched only for the visible area

The map loads a handful of small cells for wherever the viewer is looking, so
the page stays light and the whole thing remains static files on a CDN.
"""
import json
from datetime import datetime, timezone
import math
from collections import defaultdict
from pathlib import Path

from .. import config, db

CELL = 0.1           # degrees; ~11 km north-south, ~7 km east-west in NL
DATA_DIR = "ev-data"

# A handful of feed rows carry impossible coordinates: Dutch street names
# plotted at 0,0, at lat 90/lon 135, and in Kansas and India. They are a
# rounding error in count (16 of 80,018) but they render as markers in the
# wrong hemisphere, so the export clips to the Netherlands.
NL_BBOX = {"lat0": 50.6, "lat1": 53.8, "lon0": 3.2, "lon1": 7.3}


# OCPI parking_type -> one letter for the tile
_ACCESS = {"ON_STREET": "S", "PARKING_LOT": "L", "PARKING_GARAGE": "G",
           "UNDERGROUND_GARAGE": "U", "ON_DRIVEWAY": "D", "ALONG_MOTORWAY": "M"}
_PLUG = {"IEC_62196_T2": "Type 2", "IEC_62196_T2_COMBO": "CCS", "CHADEMO": "CHAdeMO",
         "IEC_62196_T1": "Type 1", "IEC_62196_T1_COMBO": "CCS1", "DOMESTIC_F": "Schuko",
         "IEC_60309_2_THREE_32": "CEE 32A", "IEC_60309_2_THREE_16": "CEE 16A"}


def _connectors(standards: str | None) -> str | None:
    if not standards:
        return None
    names = sorted({_PLUG.get(x, x) for x in standards.split(",") if x})
    return ", ".join(names) or None


def cell_key(lat: float, lon: float) -> str:
    return f"{math.floor(lon / CELL)}_{math.floor(lat / CELL)}"


def _round(v, n=5):
    return round(float(v), n)


def export() -> dict:
    root: Path = config.SITE_ROOT / DATA_DIR
    cells_dir = root / "cells"
    cells_dir.mkdir(parents=True, exist_ok=True)
    for old in cells_dir.glob("*.json"):
        old.unlink()

    rows = db.query(
        """SELECT s.station_id, s.name, s.address, s.cpo, s.lat, s.lon, s.city,
                  COUNT(DISTINCT e.evse_id)::int AS evses,
                  MAX(c.max_power_kw) AS kw,
                  ROUND(AVG(r.uptime_pct), 1) AS up,
                  COUNT(DISTINCT r.day)::int AS days,
                  l.area_id,
                  -- DISTINCT: the connector and 30-day reliability joins
                  -- repeat each evse, which read "87 of 3 charge points
                  -- out of order" on 1,976 cards until 2026-12-06.
                  COUNT(DISTINCT e.evse_id) FILTER (WHERE e.status_current IN
                    ('OUTOFORDER','INOPERATIVE'))::int AS down_now,
                  s.parking_type, s.open_247, s.charging_when_closed, s.access_type,
                  BOOL_OR(e.restrictions ? 'CUSTOMERS') AS customers_only,
                  BOOL_OR(c.standard IN ('IEC_62196_T2_COMBO','CHADEMO','IEC_62196_T1_COMBO')) AS dc,
                  BOOL_OR(e.capabilities ? 'CREDIT_CARD_PAYABLE' OR e.capabilities ? 'DEBIT_CARD_PAYABLE'
                          OR e.capabilities ? 'CONTACTLESS_CARD_SUPPORT') AS card,
                  BOOL_OR(c.format = 'CABLE') AS cable,
                  STRING_AGG(DISTINCT c.standard, ',') AS standards
           FROM station s
           JOIN evse e ON e.station_id = s.station_id
           LEFT JOIN connector c ON c.evse_id = e.evse_id
           LEFT JOIN reliability_daily r
             ON r.evse_id = e.evse_id AND r.day > current_date - 30
           LEFT JOIN station_parking_link l ON l.station_id = s.station_id
           WHERE s.lat BETWEEN %(lat0)s AND %(lat1)s
             AND s.lon BETWEEN %(lon0)s AND %(lon1)s
             -- OCPI publish=false hides a station from the operator's own
             -- listing. 782 of those stand ON_STREET, nearly all Vattenfall
             -- InCharge municipal posts, and 116 were charging a car at the
             -- last poll: real public kerbside chargers the operator withholds.
             -- Owner confirmed 2026-10-17 that known street posts were missing
             -- from the map, so street posts are shown regardless and flagged
             -- (bit 64) so the card can say the listing is the operator's gap.
             AND (s.access_type = 'FreePublic' OR s.parking_type = 'ON_STREET')
           GROUP BY s.station_id, l.area_id""",
        NL_BBOX
    )

    # Charging price per station, from the CPO ad-hoc tariffs. Where an
    # operator has not published a tariff for a station, its usual published
    # rate elsewhere is a fair estimate, and is labelled as one (src 1);
    # with nothing from the operator at all, the national median (src 2).
    cpo_median = {r["cpo"]: float(r["med"]) for r in db.query(
        """SELECT s.cpo, percentile_cont(0.5) WITHIN GROUP (ORDER BY t.price_per_kwh) AS med
           FROM station s JOIN evse e ON e.station_id = s.station_id
           JOIN connector c ON c.evse_id = e.evse_id
           JOIN LATERAL unnest(c.tariff_ids) AS tid ON true
           JOIN cpo_tariff t ON t.tariff_id = tid
           WHERE t.price_per_kwh IS NOT NULL AND s.cpo IS NOT NULL
           GROUP BY s.cpo HAVING COUNT(DISTINCT s.station_id) >= 20""")}
    national = db.one(
        """SELECT percentile_cont(0.5) WITHIN GROUP (ORDER BY price_per_kwh) AS med
           FROM cpo_tariff WHERE price_per_kwh IS NOT NULL""")["med"]
    price = {r["station_id"]: r for r in db.query(
        """SELECT s.station_id, MAX(t.price_per_kwh) AS ppk, MAX(t.start_fee) AS fee
           FROM station s
           JOIN evse e ON e.station_id = s.station_id
           JOIN connector c ON c.evse_id = e.evse_id
           JOIN LATERAL unnest(c.tariff_ids) AS tid ON true
           JOIN cpo_tariff t ON t.tariff_id = tid
           WHERE t.price_per_kwh IS NOT NULL
           GROUP BY s.station_id""")}

    # Parking windows, shared by many stations, so they are sent once and
    # referenced by id rather than copied onto every marker.
    # Each window names its fare ladder; the ladder is shipped once per code so
    # the page prices a stay the way the meter does, band by band, instead of
    # multiplying an hourly figure.
    windows = defaultdict(lambda: {"w": [], "f": {}})
    for w in db.query(
        """SELECT area_id, day_of_week, start_min, end_min, fare_code
           FROM parking_tariff WHERE fare_code IS NOT NULL"""):
        windows[w["area_id"]]["w"].append(
            [w["day_of_week"], w["start_min"], w["end_min"], w["fare_code"]])
    # Amounts keep their decimals: Amsterdam bills per minute at EUR 0.0895 or
    # 0.13416667, and rounding to cents turned EUR 5.37/h into 5.40 and the
    # EUR 8.05 centre rate into 7.80. Totals are rounded at display.
    for fp in db.query(
        """SELECT area_id, fare_code, start_min, end_min, step_min, amount
           FROM parking_fare_part ORDER BY area_id, fare_code, start_min"""):
        if fp["area_id"] in windows:
            windows[fp["area_id"]]["f"].setdefault(fp["fare_code"], []).append(
                [fp["start_min"], fp["end_min"], fp["step_min"], round(float(fp["amount"]), 6)])

    cells = defaultdict(list)
    cities = defaultdict(lambda: {"n": 0, "e": 0, "lat": 0.0, "lon": 0.0, "up": [], "kw": 0})
    used_areas = set()

    for r in rows:
        lat, lon = float(r["lat"]), float(r["lon"])
        p = price.get(r["station_id"], {})
        area = r["area_id"] if r["area_id"] in windows else None
        if area:
            used_areas.add(area)

        rec = [
            r["station_id"],
            (r["address"] or r["name"] or "Charging point").strip()[:60],
            r["cpo"] or "",
            _round(lat), _round(lon),
            float(r["kw"]) if r["kw"] else 0,
            r["evses"] or 1,
            float(r["up"]) if r["up"] is not None else None,
            round(float(p["ppk"]), 3) if p.get("ppk")
            else (round(cpo_median[r["cpo"]], 3) if r["cpo"] in cpo_median
                  else (round(float(national), 3) if national else None)),
            area,
            r["down_now"] or 0,
            0 if p.get("ppk") else (1 if r["cpo"] in cpo_median else 2),   # price source
            _ACCESS.get(r["parking_type"]),                                 # 12 where the post stands
            (1 if r["customers_only"] else 0) | (2 if r["open_247"] is False else 0) |
            (4 if r["charging_when_closed"] is False and r["open_247"] is False else 0) | (8 if r["dc"] else 0) |
            (16 if r["card"] else 0) | (32 if r["cable"] else 0) |
            (64 if r["access_type"] != "FreePublic" else 0),                # 13 access + payment flags; 64 = hidden from operator listing
            _connectors(r["standards"]),                                    # 14 plug types
            # 15 connection fee. The operator's own tariff charges one at only
            # 2,070 of 60,394 priced stations, so this is null almost
            # everywhere and the card hides the row rather than printing a
            # confident zero. Where it does exist it runs 0.35 to 5.00, which
            # on a short top-up is a bigger share of the bill than the
            # difference between two operators' per-kWh rates.
            (round(float(p["fee"]), 2) or None) if p.get("fee") else None,
        ]
        cells[cell_key(lat, lon)].append(rec)

        if r["city"]:
            c = cities[r["city"]]
            c["n"] += 1
            c["e"] += r["evses"] or 1
            c["lat"] += lat
            c["lon"] += lon
            c["kw"] = max(c["kw"], float(r["kw"]) if r["kw"] else 0)
            if r["up"] is not None:
                c["up"].append(float(r["up"]))

    for key, recs in cells.items():
        (cells_dir / f"{key}.json").write_text(
            json.dumps(recs, separators=(",", ":"), ensure_ascii=False))

    # Fast-charging hubs (150 kW+) as one small national file, so the
    # motorway network shows at every zoom with the operator's badge.
    hubs = []
    for r in db.query(
        """SELECT s.station_id, s.name, s.cpo, s.lat, s.lon,
                  MAX(c.max_power_kw) AS kw, COUNT(DISTINCT e.evse_id)::int AS pts,
                  COUNT(*) FILTER (WHERE e.status_current IN ('OUTOFORDER','INOPERATIVE'))::int AS down
           FROM station s JOIN evse e ON e.station_id = s.station_id
           JOIN connector c ON c.evse_id = e.evse_id
           WHERE s.access_type = 'FreePublic' AND s.lat BETWEEN %(lat0)s AND %(lat1)s
             AND s.lon BETWEEN %(lon0)s AND %(lon1)s
           GROUP BY s.station_id HAVING MAX(c.max_power_kw) >= 150""", NL_BBOX):
        kw = float(r["kw"])
        if kw > 1000:   # unit errors in the feed
            continue
        hubs.append([r["station_id"], r["name"], r["cpo"] or "", _round(r["lat"]), _round(r["lon"]), int(kw), r["pts"], r["down"]])
    (root / "hubs.json").write_text(json.dumps(hubs, separators=(",", ":"), ensure_ascii=False))

    # Off-street facilities (garages, P+R, terreinen) as a second tile set so
    # the same map can answer "where do I park" for any car. Record:
    # 0 id, 1 name, 2 kind, 3 lat, 4 lon, 5 capacity, 6 area id (tariff key
    # when priced, else null), 7 day max from the ladder or null.
    pcells_dir = root / "pcells"
    pcells_dir.mkdir(parents=True, exist_ok=True)
    for old in pcells_dir.glob("*.json"):
        old.unlink()
    pcells = defaultdict(list)
    for a in db.query(
        """SELECT a.area_id, a.name, a.lat, a.lon, a.capacity, a.usage,
                  EXISTS (SELECT 1 FROM parking_tariff t WHERE t.area_id = a.area_id) AS priced,
                  (SELECT MAX(daily_max) FROM parking_tariff t WHERE t.area_id = a.area_id) AS day_max
           FROM parking_area a
           WHERE a.usage IN ('GARAGEP', 'TERREINP', 'PARKRIDE', 'PR')
             AND a.lat IS NOT NULL AND a.name IS NOT NULL
             AND a.lat BETWEEN %(lat0)s AND %(lat1)s AND a.lon BETWEEN %(lon0)s AND %(lon1)s""",
        NL_BBOX):
        n = (a["name"] or "").lower()
        kind = ("pr" if a["usage"] in ("PARKRIDE", "PR") or "p+r" in n
                else "garage" if a["usage"] == "GARAGEP" else "terrein")
        if a["priced"]:
            used_areas.add(a["area_id"])
        pcells[cell_key(float(a["lat"]), float(a["lon"]))].append([
            a["area_id"], a["name"], kind, _round(a["lat"]), _round(a["lon"]),
            a["capacity"], a["area_id"] if a["priced"] else None,
            round(float(a["day_max"]), 2) if a["day_max"] is not None else None,
        ])
    for key, recs in pcells.items():
        (pcells_dir / f"{key}.json").write_text(
            json.dumps(recs, separators=(",", ":"), ensure_ascii=False))

    city_list = sorted(
        ({"name": name,
          "n": c["n"], "e": c["e"],
          "lat": _round(c["lat"] / c["n"], 4), "lon": _round(c["lon"] / c["n"], 4),
          "kw": c["kw"],
          "up": round(sum(c["up"]) / len(c["up"]), 1) if c["up"] else None}
         for name, c in cities.items() if c["n"] > 0),
        key=lambda x: -x["n"])

    (root / "cities.json").write_text(
        json.dumps(city_list, separators=(",", ":"), ensure_ascii=False))
    (root / "tariffs.json").write_text(
        json.dumps({a: windows[a] for a in used_areas},
                   separators=(",", ":"), ensure_ascii=False))

    cards = db.query(
        """SELECT DISTINCT ON (card) card, price_per_kwh, start_fee
           FROM card_tariff WHERE cpo_match = '*' AND price_per_kwh > 0
           ORDER BY card, valid_from DESC""")
    (root / "cards.json").write_text(json.dumps(
        [{"card": c["card"], "kwh": float(c["price_per_kwh"]),
          "fee": float(c["start_fee"] or 0)} for c in cards],
        separators=(",", ":"), ensure_ascii=False))

    total = sum(len(v) for v in cells.values())
    sizes = [(cells_dir / f"{k}.json").stat().st_size for k in cells]
    meta = {
        "generated": datetime.now(timezone.utc).isoformat(timespec="minutes"),
        "stations": total,
        "cells": len(cells),
        "cities": len(city_list),
        "priced_areas": len(used_areas),
        "hubs": len(hubs),
        "parking_places": sum(len(v) for v in pcells.values()),
        "parking_cells": len(pcells),
        "largest_cell_kb": round(max(sizes) / 1024, 1) if sizes else 0,
        "cities_json_kb": round((root / "cities.json").stat().st_size / 1024, 1),
        "days_measured": db.one(
            "SELECT COUNT(DISTINCT day) AS d FROM reliability_daily")["d"] or 0,
    }
    # Freshness, read by scripts/qa/site_check.py. The charging tariffs went
    # unrefreshed for six weeks (2026-09-28 to 2026-11-09) with nothing saying so.
    for key, url in (("tariffs_fetched", config.OCPI_TARIFFS_URL),
                     ("locations_fetched", config.OCPI_LOCATIONS_URL)):
        r = db.one("SELECT fetched_at FROM fetch_state WHERE url = %s", (url,))
        meta[key] = r["fetched_at"].isoformat(timespec="minutes") if r and r["fetched_at"] else None
    # Per operator: stations in the feed in the last 2 days vs ever. TotalEnergies
    # dropped from 8,926 to 14 in the NDW feed on 2026-11-08.
    meta["operators"] = {r["cpo"]: [r["live"], r["total"]] for r in db.query(
        "SELECT COALESCE(cpo, '') AS cpo, COUNT(*) FILTER (WHERE last_seen > now() - interval '2 days') AS live,"
        " COUNT(*) AS total FROM station GROUP BY 1 HAVING COUNT(*) >= 500")}
    (root / "meta.json").write_text(json.dumps(meta, separators=(",", ":")))
    return meta
