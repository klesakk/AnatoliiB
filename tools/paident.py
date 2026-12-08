import io
p = "services/tokeninfo.py"
s = io.open(p, encoding="utf-8").read()
a = '    try:\n        _pr = _f((out.get("pair") or {}).get("priceUsd"))\n'
assert s.count(a) == 1, ("a", s.count(a))
b = ('    _pa0 = (out.get("pair") or {}).get("pairAddress") or ""\n'
     '    if _pa0 and _raw(_pa0) == _raw(addr):\n'
     '        out["pair"]["dexId"] = "presale"\n'
     + a)
s = s.replace(a, b, 1)
io.open(p, "w", encoding="utf-8").write(s)
print("ok")
