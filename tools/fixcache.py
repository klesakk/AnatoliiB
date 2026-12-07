import pathlib
p = pathlib.Path("tg.py"); s = p.read_text(encoding="utf-8")
def r(a, b):
    global s
    assert s.count(a) == 1, (a[:45], s.count(a))
    s = s.replace(a, b, 1)
r("""    hit = _CHART.get(pid)
    _stale = False
    if hit:
        path = hit
        _stale = time.time() - _CHART_AT.get(pid, 0) >= 12
""",
  """    hit = _CHART.get(pid)
    _stale = time.time() - _CHART_AT.get(pid, 0) >= 12
    if hit and not _stale:
        path = hit
""")
r("time.time() - _CHART_AT.get(ck, 0) < 90:", "time.time() - _CHART_AT.get(ck, 0) < 25:")
p.write_text(s, encoding="utf-8")
print("ok")
