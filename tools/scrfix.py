import io
p = "tg.py"
s = io.open(p, encoding="utf-8").read()
a = "async def ton_pos_card(uid: int, pid: int, sig: str = \"\", fresh: bool = False):\n"
assert s.count(a) == 1, ("a", s.count(a))
s = s.replace(a, a + '    STATE_DATA.setdefault(uid, {})["scr"] = "card"\n', 1)
b = "async def screen_positions(bot: Bot, uid: int, chat_id: int, page: int = 0):\n"
assert s.count(b) == 1, ("b", s.count(b))
s = s.replace(b, b + '    STATE_DATA.setdefault(uid, {})["scr"] = "pos"\n', 1)
c = '''            _v2 = await asyncio.to_thread(_calc, part)
            if _v2 != _vals:
'''
assert s.count(c) == 1, ("c", s.count(c))
s = s.replace(c, '''            _v2 = await asyncio.to_thread(_calc, part)
            if _v2 != _vals and STATE_DATA.get(uid, {}).get("scr") == "pos":
''', 1)
d = '''    path = ""
    hit = _CHART.get(pid)
    _stale = time.time() - _CHART_AT.get(pid, 0) >= 45
'''
assert s.count(d) == 1, ("d", s.count(d))
s = s.replace(d, '''    path = ""
    _ck = "c:%d" % pid
    hit = _CHART.get(_ck)
    _stale = time.time() - _CHART_AT.get(_ck, 0) >= 45
''', 1)
e = '''    if path:
        if not _stale:
            _CHART[pid] = path
            _CHART_AT[pid] = time.time()
'''
assert s.count(e) == 1, ("e", s.count(e))
s = s.replace(e, '''    if path:
        if not _stale:
            _CHART[_ck] = path
            _CHART_AT[_ck] = time.time()
''', 1)
io.open(p, "w", encoding="utf-8").write(s)
print("ok")
