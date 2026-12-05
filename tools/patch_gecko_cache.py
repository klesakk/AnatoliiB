import pathlib
p = pathlib.Path("/opt/pumprdr/services/engines.py")
s = p.read_text(encoding="utf-8")
old = '''async def _new_pools() -> list[dict]:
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
    rows = await asyncio.to_thread(get_gecko)'''
new = '''_GECKO_C = {"ts": 0.0, "rows": [], "block": 0.0}


def _gecko_rows() -> list:
    now = time.time()
    if now < _GECKO_C["block"] or now - _GECKO_C["ts"] < 40:
        return _GECKO_C["rows"]
    try:
        r = requests.get(GECKO_NEW, params={"page": 1}, timeout=10,
                         headers={"Accept": "application/json"})
        if r.status_code == 429:
            _GECKO_C["block"] = now + 90
            return _GECKO_C["rows"]
        if r.status_code != 200:
            return _GECKO_C["rows"]
        _GECKO_C["rows"] = ((r.json() or {}).get("data")) or []
        _GECKO_C["ts"] = now
        return _GECKO_C["rows"]
    except Exception:
        return _GECKO_C["rows"]


async def _new_pools() -> list[dict]:
    feed = await asyncio.to_thread(_pump_feed)
    rows = await asyncio.to_thread(_gecko_rows)'''
assert s.count(old) == 1
p.write_text(s.replace(old, new), encoding="utf-8")
print("ok")
