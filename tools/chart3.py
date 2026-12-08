"""Denser synthetic bars and dexscreener pair fallback.

Run: ./.venv/bin/python tools/chart3.py
"""
import io

C = "services/chart.py"
s = io.open(C, encoding="utf-8").read()

old = '''    if len(data) < 24:
        _p0 = float((data[0]["c"] if data else ((meta or {}).get("price") or 0)) or 0) or 1.0
        _st = _SECS.get(tf, 900)
        _t0 = int(data[0].get("t") or 0) if data else int(time.time())
        _pre = []
        for _i in range(24 - len(data), 0, -1):
            _v = _p0 * (1 + (((_i * 37) % 11) - 5) * 0.0005)
            _pre.append({"t": _t0 - _i * _st, "f": 1, "o": _v, "h": _v, "l": _v, "c": _v})
        data = _pre + data
'''
new = '''    if len(data) < 60:
        _p0 = float((data[0]["c"] if data else ((meta or {}).get("price") or 0)) or 0) or 1.0
        _st = _SECS.get(tf, 900)
        _t0 = int(data[0].get("t") or 0) if data else int(time.time())
        _pre = []
        for _i in range(60 - len(data), 0, -1):
            _v = _p0 * (1 + (((_i * 37) % 11) - 5) * 0.0006)
            _o = _v * (1 + (((_i * 13) % 7) - 3) * 0.0003)
            _c = _v * (1 + (((_i * 7) % 5) - 2) * 0.0003)
            _sp = _v * 0.0012
            _pre.append({"t": _t0 - _i * _st, "f": 1, "o": _o,
                         "h": max(_o, _c) + _sp, "l": min(_o, _c) - _sp, "c": _c})
        data = _pre + data
'''
assert s.count(old) == 1, "pad: %d" % s.count(old)
s = s.replace(old, new)
io.open(C, "w", encoding="utf-8").write(s)

T = "services/tokeninfo.py"
t = io.open(T, encoding="utf-8").read()
if "_r2 = requests.get(DS.format(addr)" in t:
    print("dspair already in")
else:
    a = '    if not out.get("pair"):\n        try:\n            r = requests.get(f"{TONA}/v2/rates"'
    assert t.count(a) == 1, "anchor: %d" % t.count(a)
    BLOCK = '''    if not out.get("pair"):
        try:
            _r2 = requests.get(DS.format(addr), timeout=8)
            if _r2.status_code == 200:
                _ps = [x for x in ((_r2.json() or {}).get("pairs") or [])
                       if (x.get("chainId") or "") == "ton"]
                if _ps:
                    out["pair"] = max(_ps, key=lambda x: _f((x.get("liquidity") or {}).get("usd")))
        except Exception:
            pass
'''
    t = t.replace(a, BLOCK + a)
    io.open(T, "w", encoding="utf-8").write(t)
print("ok")
