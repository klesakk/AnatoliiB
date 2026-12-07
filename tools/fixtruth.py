import pathlib
c = pathlib.Path("services/chart.py"); s = c.read_text(encoding="utf-8")
a = "    _real = [c for c in cs if not c.get(\"f\")] or cs"
assert s.count(a) == 1
s = s.replace(a, a + '''
    if _real and _b > 0:
        _last = dict(_real[-1])
        _last["c"] = _b
        _last["h"] = max(float(_last.get("h") or _b), _b)
        _last["l"] = min(float(_last.get("l") or _b), _b)
        _real[-1] = _last''', 1)
c.write_text(s, encoding="utf-8")
print("truth ok")
