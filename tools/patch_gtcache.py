from pathlib import Path
p = Path("services/tokeninfo.py")
s = p.read_text(encoding="utf-8")
old = '''def _gt(q: str, net: str) -> list:
    try:
        r = requests.get(GT_SEARCH.format(quote(q), net), headers=GTH, timeout=6)
        if r.status_code != 200:
            return []
        return (r.json() or {}).get("data") or []
    except Exception:
        return []'''
new = '''_GS: dict = {}


def _gt(q: str, net: str) -> list:
    key = ((q or "").lower(), net)
    hit = _GS.get(key)
    if hit and _t.time() - hit[0] < 20:
        return hit[1]
    data = []
    for i in range(3):
        try:
            r = requests.get(GT_SEARCH.format(quote(q), net), headers=GTH, timeout=6)
            if r.status_code == 429:
                time.sleep(0.7 * (i + 1))
                continue
            if r.status_code != 200:
                break
            data = (r.json() or {}).get("data") or []
            break
        except Exception:
            break
    if data:
        if len(_GS) > 300:
            _GS.clear()
        _GS[key] = (_t.time(), data)
    return data'''
assert s.count(old) == 1, s.count(old)
p.write_text(s.replace(old, new), encoding="utf-8")
print("written")
