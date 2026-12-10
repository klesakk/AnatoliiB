"""Serve cached card metrics immediately; prewarm the top rows."""
t = "/opt/pumprdr/tg.py"
s = open(t).read()

a = '''    _hitm = _METRICS.get(_mk)
    if _hitm and time.time() - _hitm[0] < 60:
        m = _hitm[1]
        asyncio.create_task(pos_metrics(uid, pid))
    else:
        m = await pos_metrics(uid, pid)'''
assert s.count(a) == 1, ("hit", s.count(a))
s = s.replace(a, '''    _hitm = _METRICS.get(_mk)
    if _hitm:
        m = _hitm[1]
        if time.time() - _hitm[0] > 20:
            asyncio.create_task(pos_metrics(uid, pid))
    else:
        m = await pos_metrics(uid, pid)''')

a = "async def _pnl_warm():"
assert s.count(a) == 1, ("warm", s.count(a))
s = s.replace(a, '''async def _card_warm(uid: int, pids: list) -> None:
    """Precompute card metrics so opening from the list is instant."""
    for pid in pids:
        if any(k.startswith("%d:" % pid) for k in _METRICS):
            continue
        try:
            await pos_metrics(uid, pid)
        except Exception:
            pass


async def _pnl_warm():''')

a = '''    if _need:
        try:
            _v2 = await asyncio.to_thread(_calc, part)'''
assert s.count(a) == 1, ("need", s.count(a))
s = s.replace(a, '''    asyncio.create_task(_card_warm(uid, [p["id"] for p in part[:3]]))
    if _need:
        try:
            _v2 = await asyncio.to_thread(_calc, part)''')
open(t, "w").write(s)
print("patched")
