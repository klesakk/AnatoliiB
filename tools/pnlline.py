"""Sell payout is the payout; entry is the marginal price at open."""
t = "/opt/pumprdr/services/ton_trading.py"
s = open(t).read()

a = '            filled = _paid + _dd_excess(row["address"], t0) - _dd_out(row["address"], t0)'
assert s.count(a) == 2, ("filled", s.count(a))
s = s.replace(a, "            filled = _paid")
open(t, "w").write(s)
print("trading ok")

p = "/opt/pumprdr/tg.py"
s = open(p).read()

a = '_FXC: dict = {}\n_SYM: dict = {}'
assert s.count(a) == 1, ("dicts", s.count(a))
s = s.replace(a, '''_FXC: dict = {}
_SYM: dict = {}
_ENTRY: dict = {}


def _ent_save(pid: int, px: float) -> None:
    """Persist the marginal entry price of a fresh position."""
    try:
        c = _conn()
        try:
            c.execute("UPDATE positions SET entry_price=? WHERE id=? AND status='open'",
                      (str(px), pid))
            c.commit()
        finally:
            c.close()
    except Exception:
        pass''')

a = '    px = (_pv * usd) if _pv > 0 else float(ex.get("price") or 0)'
assert s.count(a) == 1, ("px", s.count(a))
s = s.replace(a, a + '''
    try:
        _op = str(pos.get("opened_at") or "")[:19]
        _age = time.time() - time.mktime(time.strptime(_op, "%Y-%m-%d %H:%M:%S")) + time.timezone
    except Exception:
        _age = 0.0
    if _pv > 0 and _age < 600:
        _eh = _ENTRY.get(pid)
        if _eh:
            _e_ton0 = _eh[1]
        else:
            _ENTRY[pid] = (time.time(), _pv)
            _e_ton0 = _pv
            asyncio.create_task(asyncio.to_thread(_ent_save, pid, _pv))''')
open(p, "w").write(s)
print("tg ok")
