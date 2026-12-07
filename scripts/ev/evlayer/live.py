"""Live charger status for the map: free, in use, broken, per station.

The NDW feed reports every charge point's OCPI status and refreshes every few
minutes; the site itself publishes once a day. This step runs after each
collector poll, writes one small JSON file per half-degree region, and (only
when allowed) uploads them to a public Cloudflare R2 bucket the map reads.

Owner chose R2 on 2026-12-06. Spend rule: uploads default to zero. A real
upload needs --allow-uploads N, a monthly ceiling checked per file against a
ledger on disk, so a runaway timer cannot run past the free tier (1M writes a
month; ~90 regions x 48 polls x 31 days is ~135k).

Free means AVAILABLE. In use means CHARGING, OCCUPIED, RESERVED or BLOCKED.
This is not the uptime mapping in status.py, where CHARGING counts as
working; here a charging post is taken.

Credentials live in ~/.secrets/r2-live.env (mode 600), never in the repo:
  R2_ACCOUNT_ID=...  R2_ACCESS_KEY_ID=...  R2_SECRET_ACCESS_KEY=...
  R2_BUCKET=pn-live  R2_PUBLIC_URL=https://...
"""
import datetime as dt
import gzip
import hashlib
import hmac
import json
import os
import urllib.request
from pathlib import Path

from . import config, db

FREE = ("AVAILABLE",)
BUSY = ("CHARGING", "OCCUPIED", "RESERVED", "BLOCKED")
DOWN = ("OUTOFORDER", "INOPERATIVE")
SECRETS = Path(os.path.expanduser("~/.secrets/r2-live.env"))
OUT = config.CACHE / "live"
LEDGER = config.CACHE / "r2_ledger.json"


def snapshot() -> dict:
    """Region key "x_y", floor of lon*2 and lat*2 (half-degree squares) -> {station id: [free, busy, down, total]}.

    Full ids: operator prefixes made the first 10 characters clash 1,808
    times. The map only fetches the regions in view; Amsterdam's
    whole degree was 300 kB gzipped, so regions are half a degree."""
    rows = db.query(
        """SELECT s.station_id, s.lat, s.lon,
                  COUNT(DISTINCT e.evse_id) FILTER (WHERE e.status_current = ANY(%(free)s))::int AS free,
                  COUNT(DISTINCT e.evse_id) FILTER (WHERE e.status_current = ANY(%(busy)s))::int AS busy,
                  COUNT(DISTINCT e.evse_id) FILTER (WHERE e.status_current = ANY(%(down)s))::int AS down,
                  COUNT(DISTINCT e.evse_id) FILTER (WHERE e.status_current <> 'REMOVED')::int AS total
           FROM station s JOIN evse e ON e.station_id = s.station_id
           WHERE s.lat IS NOT NULL AND s.lon IS NOT NULL
           GROUP BY s.station_id, s.lat, s.lon""",
        {"free": list(FREE), "busy": list(BUSY), "down": list(DOWN)})
    regions: dict[str, dict] = {}
    for r in rows:
        if not r["total"] or not (r["free"] or r["busy"] or r["down"]):
            continue   # operator reports nothing usable for this station
        key = f"{int(float(r['lon']) * 2 // 1)}_{int(float(r['lat']) * 2 // 1)}"
        regions.setdefault(key, {})[str(r["station_id"])] = [r["free"], r["busy"], r["down"], r["total"]]
    return regions


def write(regions: dict) -> list[Path]:
    OUT.mkdir(parents=True, exist_ok=True)
    stamp = dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat()
    paths = []
    for key, stations in regions.items():
        p = OUT / f"{key}.json"
        p.write_text(json.dumps({"t": stamp, "s": stations}, separators=(",", ":")), "utf-8")
        paths.append(p)
    return paths


def _secrets() -> dict:
    if not SECRETS.exists():
        return {}
    out = {}
    for line in SECRETS.read_text().splitlines():
        if "=" in line and not line.lstrip().startswith("#"):
            k, v = line.split("=", 1)
            out[k.strip()] = v.strip().strip('"')
    return out


def _put(s: dict, key: str, body: bytes) -> int:
    """One S3 PUT to R2, SigV4 by hand so the collector needs no new package."""
    host = f"{s['R2_ACCOUNT_ID']}.r2.cloudflarestorage.com"
    path = f"/{s['R2_BUCKET']}/{key}"
    now = dt.datetime.now(dt.timezone.utc)
    amz, day = now.strftime("%Y%m%dT%H%M%SZ"), now.strftime("%Y%m%d")
    payload = hashlib.sha256(body).hexdigest()
    headers = {"host": host, "x-amz-content-sha256": payload, "x-amz-date": amz,
               "content-type": "application/json", "content-encoding": "gzip",
               "cache-control": "public, max-age=120"}
    signed = ";".join(sorted(headers))
    canon = "\n".join(["PUT", path, "", "".join(f"{k}:{headers[k]}\n" for k in sorted(headers)), signed, payload])
    scope = f"{day}/auto/s3/aws4_request"
    to_sign = "\n".join(["AWS4-HMAC-SHA256", amz, scope, hashlib.sha256(canon.encode()).hexdigest()])
    k = ("AWS4" + s["R2_SECRET_ACCESS_KEY"]).encode()
    for part in (day, "auto", "s3", "aws4_request"):
        k = hmac.new(k, part.encode(), hashlib.sha256).digest()
    sig = hmac.new(k, to_sign.encode(), hashlib.sha256).hexdigest()
    headers["authorization"] = (f"AWS4-HMAC-SHA256 Credential={s['R2_ACCESS_KEY_ID']}/{scope}, "
                                f"SignedHeaders={signed}, Signature={sig}")
    req = urllib.request.Request(f"https://{host}{path}", data=body, method="PUT",
                                 headers={k2: v for k2, v in headers.items() if k2 != "host"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.status


def publish(allow_uploads: int = 0) -> dict:
    """Write the region files; upload them only within the monthly ceiling."""
    regions = snapshot()
    paths = write(regions)
    plan = {"regions": len(paths), "stations": sum(len(v) for v in regions.values()),
            "bytes_gz": sum(len(gzip.compress(p.read_bytes())) for p in paths), "out": str(OUT)}
    month = dt.date.today().strftime("%Y-%m")
    ledger = json.loads(LEDGER.read_text()) if LEDGER.exists() else {}
    used = ledger.get(month, 0)
    plan.update({"uploads_this_month": used, "ceiling": allow_uploads})
    s = _secrets()
    if not allow_uploads:
        plan["mode"] = "dry-run: nothing uploaded (pass --allow-uploads N)"
        return plan
    if not s:
        plan["mode"] = f"no credentials at {SECRETS}; nothing uploaded"
        return plan
    sent = 0
    for p in paths:
        if used + sent >= allow_uploads:
            plan["stopped"] = f"monthly ceiling {allow_uploads} reached"
            break
        _put(s, f"live/{p.name}", gzip.compress(p.read_bytes()))
        sent += 1
        ledger[month] = used + sent
        LEDGER.write_text(json.dumps(ledger))   # per file, so a crash cannot undercount
    plan.update({"mode": "uploaded", "sent": sent, "uploads_this_month": used + sent})
    return plan
