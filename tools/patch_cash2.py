p = "/opt/pumprdr/tg.py"
s = open(p).read()
assert '"worth"' in s

old = '''    spent, spent_total, pnl_total, spent_left, _m = await asyncio.to_thread(_pnl)
    _cash = (pnl_total + spent_total - spent_left) / LAMPORTS
    if _mb and time.time() - _mb[0] < 120:
        try:
            _cash = float(_mb[1]["worth"]) * pct / 100.0
            out = _cash * LAMPORTS
        except Exception:
            pass
    _rem = out * (100 - pct) / pct if pct < 100 else 0.0'''
assert s.count(old) == 1
s = s.replace(old, '''    spent, spent_total, pnl_total, spent_left, _m = await asyncio.to_thread(_pnl)
    _mb = _MBASE.get(pid)
    _got = out
    _cash = (pnl_total + spent_total - spent_left) / LAMPORTS
    if _mb and time.time() - _mb[0] < 120:
        try:
            _cash = float(_mb[1]["worth"]) * pct / 100.0
        except Exception:
            pass
    _rem = _cash * (100 - pct) / pct if pct < 100 else 0.0''')

old = '''    _mb = _MBASE.get(pid)
    _mk = ""'''
assert s.count(old) == 1
s = s.replace(old, '''    _mk = ""''')

old = 'f"получено: <b>{sol_str(out)} {unit_of(chain_of(uid))}</b>\\n"'
assert s.count(old) == 2, s.count(old)
s = s.replace(old, 'f"получено: <b>{sol_str(_got)} {unit_of(chain_of(uid))}</b>\\n"')

open(p, "w").write(s)
print("patched")
