p = "tg.py"
s = open(p).read()

old = '''    if _pv <= 0 and worth > 0 and tok and gross > 0:
        _pv = worth / tok
    if _pv <= 0:
        try:
            _pv = float(_pt0 or ((px / usd) if (usd and px) else 0.0) or 0.0)
        except Exception:
            _pv = 0.0'''
assert s.count(old) == 1
new = '''    if _pv <= 0:
        try:
            _pv = float(_pt0 or ((px / usd) if (usd and px) else 0.0) or 0.0)
        except Exception:
            _pv = 0.0
    if _pv <= 0 and worth > 0 and tok and gross > 0:
        _pv = worth / tok'''
s = s.replace(old, new)

old = "    _e_ton0 = (spent / tok) if tok else 0.0"
assert s.count(old) == 1
new = '''    _ss = int(pos["spent_start"] or 0) / LAMPORTS
    _as = int(pos["amount_start"] or 0) / (10 ** dec)
    _e_ton0 = (_ss / _as) if (_ss > 0 and _as > 0) else ((spent / tok) if tok else 0.0)'''
s = s.replace(old, new)

old = '''    _pc = _PNLC.get(pid)
    if _pc and time.time() - _pc[0] < 120 and _pv > 0:
        pnl = _pc[2]'''
assert s.count(old) == 1
new = '''    _pc = _PNLC.get(pid)
    if _pc and time.time() - _pc[0] < 120 and _pv <= 0:
        pnl = _pc[2]
    if _pv > 0:
        _pxt = _pv'''
s = s.replace(old, new)
open(p, "w").write(s)
print("patched")
