from pathlib import Path

p = Path("tg.py")
s = p.read_text(encoding="utf-8")


def sub(a, b, name):
    global s
    assert s.count(a) == 1, (name, s.count(a))
    s = s.replace(a, b)


sub('''    m = await pos_metrics(uid, pid)
    if not m:
        return "", "\u043f\u043e\u0437\u0438\u0446\u0438\u044f \u043d\u0435 \u043d\u0430\u0439\u0434\u0435\u043d\u0430", kb_back()''',
    '''    _mk = "%d:15" % pid
    _hitm = _METRICS.get(_mk)
    if _hitm and time.time() - _hitm[0] < 90:
        m = _hitm[1]
        asyncio.create_task(pos_metrics(uid, pid))
    else:
        m = await pos_metrics(uid, pid)
    if not m:
        return "", "\u043f\u043e\u0437\u0438\u0446\u0438\u044f \u043d\u0435 \u043d\u0430\u0439\u0434\u0435\u043d\u0430", kb_back()''',
    "metrics stale")

sub('''    path = ""
    hit = _CHART.get(pid)
    if hit and time.time() - _CHART_AT.get(pid, 0) < 12:
        path = hit
    elif len(m["ohlc"] or []) >= 2:''',
    '''    path = ""
    hit = _CHART.get(pid)
    _stale = False
    if hit:
        path = hit
        _stale = time.time() - _CHART_AT.get(pid, 0) >= 12
    if not path and len(m["ohlc"] or []) >= 2:''',
    "chart stale")

sub('''    if path:
        _CHART[pid] = path
        _CHART_AT[pid] = time.time()
    else:
        path = _CHART.get(pid) or ""''',
    '''    if path:
        if not _stale:
            _CHART[pid] = path
            _CHART_AT[pid] = time.time()
    else:
        path = _CHART.get(pid) or ""''',
    "chart tail")

p.write_text(s, encoding="utf-8")
print("ok")
