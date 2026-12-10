p = "/opt/pumprdr/tg.py"
s = open(p).read()
old = '''    _got = out
    _cash = (pnl_total + spent_total - spent_left) / LAMPORTS
    if _mb and time.time() - _mb[0] < 120:
        try:
            _cash = float(_mb[1]["worth"]) * pct / 100.0
        except Exception:
            pass
    _rem = _cash * (100 - pct) / pct if pct < 100 else 0.0'''
assert s.count(old) == 1
new = '''    _got = out
    _cash = _got / LAMPORTS
    _mw = 0.0
    if _mb and time.time() - _mb[0] < 120:
        try:
            _mw = float(_mb[1]["worth"])
        except Exception:
            _mw = 0.0
    if pct >= 100:
        _rem = 0.0
    elif _mw > 0:
        _rem = _mw * (100 - pct) / 100.0
    else:
        _rem = _got * (100 - pct) / pct / LAMPORTS'''
s = s.replace(old, new)
open(p, "w").write(s)
print("patched")
