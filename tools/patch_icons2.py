from pathlib import Path
p = Path("services/tokeninfo.py")
s = p.read_text(encoding="utf-8")
a = '''    if not rows:
        rows = list(out.values())
    rows.sort(key=lambda x: (_rank(x, q), -x["liq"]))
    return rows[:limit]'''
b = '''    if not rows:
        rows = list(out.values())
    rows.sort(key=lambda x: (_rank(x, q), -x["liq"]))
    try:
        _im = {a.get("mint"): a.get("image_url") or "" for a in _assets()}
        for x in rows:
            if not x.get("icon"):
                x["icon"] = _im.get(x["mint"]) or ""
    except Exception:
        pass
    return rows[:limit]'''
assert s.count(a) == 1, s.count(a)
p.write_text(s.replace(a, b), encoding="utf-8")
print("written")
