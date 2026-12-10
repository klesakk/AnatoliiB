p = "tg.py"
s = open(p).read()
old = '''    _cash = (pnl_total + spent_total - spent_left) / LAMPORTS
    _rem = out * (100 - pct) / pct if pct < 100 else 0.0'''
assert s.count(old) == 1
new = '''    _cash = (pnl_total + spent_total - spent_left) / LAMPORTS
    if _mb and time.time() - _mb[0] < 120:
        try:
            _cash = float(_mb[1]["worth"]) * pct / 100.0
            out = _cash * LAMPORTS
        except Exception:
            pass
    _rem = out * (100 - pct) / pct if pct < 100 else 0.0'''
s = s.replace(old, new)
open(p, "w").write(s)
print("patched")
