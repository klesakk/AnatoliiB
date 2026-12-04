import pathlib
P = pathlib.Path("tg.py")
s = P.read_text(encoding="utf-8")
old = '''_CHART_AT: dict = {}'''
assert s.count(old) == 1, "def"
s = s.replace(old, '''_CHART_AT: dict = {}
_MBASE: dict = {}''')
old = '''    m = await pos_metrics(uid, pid, tf)'''
assert s.count(old) == 1, "call"
s = s.replace(old, '''    _bk = _MBASE.get(pid)
    if _bk and time.time() - _bk[0] < 45:
        m = _bk[1]
    else:
        m = await pos_metrics(uid, pid, tf)
        if m:
            _MBASE[pid] = (time.time(), m)''')
P.write_text(s, encoding="utf-8")
print("ok")
