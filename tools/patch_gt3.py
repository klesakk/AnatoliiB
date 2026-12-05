from pathlib import Path
p = Path("services/tokeninfo.py")
s = p.read_text(encoding="utf-8")
a = '''    data = []
    for i in range(2):
        try:
            r = requests.get(GT_SEARCH.format(quote(q), net), headers=GTH, timeout=3)
            if r.status_code == 429:
                time.sleep(0.35 * (i + 1))
                continue
            if r.status_code != 200:
                break
            data = (r.json() or {}).get("data") or []
            break
        except Exception:
            break'''
b = '''    data = []
    try:
        r = requests.get(GT_SEARCH.format(quote(q), net), headers=GTH, timeout=1.5)
        if r.status_code == 200:
            data = (r.json() or {}).get("data") or []
    except Exception:
        data = []'''
assert s.count(a) == 1, s.count(a)
p.write_text(s.replace(a, b), encoding="utf-8")
print("written")
