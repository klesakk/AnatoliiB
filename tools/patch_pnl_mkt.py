p = "/opt/pumprdr/tg.py"
s = open(p).read()
old = '''    _got = out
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
        _rem = _got * (100 - pct) / pct / LAMPORTS
    out_total = _cash + _rem
    res_pct = ((out_total * LAMPORTS - spent_total) / spent_total * 100) if spent_total else 0.0'''
assert s.count(old) == 1
new = '''    _got = out
    _mw = 0.0
    _mp = None
    if _mb and time.time() - _mb[0] < 120:
        try:
            _mw = float(_mb[1]["worth"])
            _mp = float(_mb[1]["pnl"])
        except Exception:
            _mw = 0.0
            _mp = None
    _cash = (_mw * pct / 100.0) if _mw > 0 else (_got / LAMPORTS)
    _rem = _cash * (100 - pct) / pct if pct < 100 else 0.0
    out_total = _cash + _rem
    res_pct = _mp if _mp is not None else (
        ((_got / LAMPORTS - spent_total) / spent_total * 100) if spent_total else 0.0)'''
s = s.replace(old, new)
open(p, "w").write(s)
print("patched")
