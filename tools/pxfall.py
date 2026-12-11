"""Never report -100% when the price simply failed to resolve."""
p = "/opt/pumprdr/tg.py"
s = open(p).read()

a = '''        if _sn > 0 and usd:
            _pv = _sn / usd'''
assert s.count(a) == 1, ("snap", s.count(a))
s = s.replace(a, '''        if _sn > 0 and usd:
            _pv = _sn / usd
    if _pv <= 0:
        _ph = _METRICS.get("%d:15" % pid)
        if _ph:
            _pv = float((_ph[1] or {}).get("px_ton") or 0)
    if _pv <= 0 and ex.get("price") and usd:
        _pv = float(ex.get("price")) / usd''')
open(p, "w").write(s)
print("patched")
