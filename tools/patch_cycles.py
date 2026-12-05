import pathlib
p = pathlib.Path("/opt/pumprdr/services/engines.py")
s = p.read_text(encoding="utf-8")

a0 = "DIVS = "
assert s.count(a0) == 1
s = s.replace(a0, '''_RECENT: dict = {}


def _recently_bought(mint: str, ttl: float = 180.0) -> bool:
    now = time.time()
    if len(_RECENT) > 500:
        for _k in [k for k, v in _RECENT.items() if v < now - ttl]:
            _RECENT.pop(_k, None)
    t = _RECENT.get(mint)
    return bool(t and now - t < ttl)


def _mark_bought(mint: str) -> None:
    _RECENT[mint] = time.time()


DIVS = ''')

a1 = '''            amt = min(int(nano), _max_pos(c, cl["id"]))
            if amt <= 0:
                return None
'''
assert s.count(a1) == 1
s = s.replace(a1, a1 + '''            if _recently_bought(mint):
                return ("dup",)
            _mark_bought(mint)
''')

a2 = '''    if res[0] == "skip":
        print("skip", mint, res[1])
        return
'''
assert s.count(a2) == 1
s = s.replace(a2, a2 + '''    if res[0] == "dup":
        return
''')

a3 = '''                    for mint in mints[:3]:
                        await _buy_ton(bot, cfg, uid, mint, amt, "копия", src=target)'''
assert s.count(a3) == 1
s = s.replace(a3, '''                    for mint in mints[:3]:
                        if _recently_bought(mint):
                            continue
                        if await asyncio.to_thread(_has_open, cfg, uid, mint):
                            continue
                        await _buy_ton(bot, cfg, uid, mint, amt, "копия", src=target)''')

a4 = '''                        jobs = []
'''
assert s.count(a4) == 1
s = s.replace(a4, '''                        if _recently_bought(mint):
                            continue
                        jobs = []
''')

a5 = 'int((v or {}).get("max_age") or 2700)'
assert s.count(a5) == 1
s = s.replace(a5, 'int((v or {}).get("max_age") or 600)')
a6 = '] or [2700])'
assert s.count(a6) == 1
s = s.replace(a6, '] or [600])')
p.write_text(s, encoding="utf-8")
print("ok")
