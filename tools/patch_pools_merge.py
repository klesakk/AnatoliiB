import re, pathlib
p = pathlib.Path("/opt/pumprdr/services/engines.py")
s = p.read_text(encoding="utf-8")
rx = re.compile(r"async def _new_pools\(\) -> list\[dict\]:.*?(?=\n\ndef _has_open)", re.S)
assert len(rx.findall(s)) == 1
new = '''async def _new_pools() -> list[dict]:
    def get_gecko():
        try:
            r = requests.get(GECKO_NEW, params={"page": 1}, timeout=10,
                             headers={"Accept": "application/json"})
            if r.status_code != 200:
                return []
            return ((r.json() or {}).get("data")) or []
        except Exception:
            return []

    feed = await asyncio.to_thread(_pump_feed)
    rows = await asyncio.to_thread(get_gecko)
    out = list(feed)
    seen = {p["mint"] for p in out}
    for p in rows:
        at = p.get("attributes") or {}
        rel = (((p.get("relationships") or {}).get("base_token") or {}).get("data")) or {}
        tid = rel.get("id") or ""
        if "_" not in tid:
            continue
        mint = tid.split("_", 1)[1]
        if mint == NATIVE_TON or mint in seen:
            continue
        seen.add(mint)
        born = 0
        try:
            from datetime import datetime, timezone
            born = int(datetime.strptime(str(at.get("pool_created_at") or ""),
                                         "%Y-%m-%dT%H:%M:%SZ")
                       .replace(tzinfo=timezone.utc).timestamp())
        except Exception:
            born = 0
        _dx = ((((p.get("relationships") or {}).get("dex") or {}).get("data")) or {}).get("id") or ""
        out.append({"mint": mint, "liq": float(at.get("reserve_in_usd") or 0),
                    "dex": _dx, "born": born})
    return out'''
s = rx.sub(lambda m: new, s, count=1)
p.write_text(s, encoding="utf-8")
print("ok")
