from pathlib import Path
p = Path("services/tokeninfo.py")
s = p.read_text(encoding="utf-8")

a0 = "import requests, time\n"
assert s.count(a0) == 1, s.count(a0)
if "from urllib.parse import quote" not in s:
    s = s.replace(a0, a0 + "from urllib.parse import quote\n", 1)

a = '''def _gt(q: str, net: str) -> list:
    try:
        r = requests.get(GT_SEARCH.format(quote(q), net), headers=GTH, timeout=6)
        if r.status_code != 200:
            return []
        return (r.json() or {}).get("data") or []
    except Exception:
        return []'''
b = '''_GS: dict = {}


def _gt(q: str, net: str) -> list:
    key = ((q or "").lower(), net)
    hit = _GS.get(key)
    if hit and time.time() - hit[0] < 15:
        return hit[1]
    data = []
    for i in range(2):
        try:
            r = requests.get(GT_SEARCH.format(quote(q), net), headers=GTH, timeout=2)
            if r.status_code == 429:
                time.sleep(0.25 * (i + 1))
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
        _GS[key] = (time.time(), data)
    return data'''
assert s.count(a) == 1, s.count(a)
p.write_text(s.replace(a, b), encoding="utf-8")
print("written")
