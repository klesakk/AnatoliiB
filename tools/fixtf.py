import pathlib
t = pathlib.Path("tg.py"); s = t.read_text(encoding="utf-8")
def r(a, b, n=1):
    global s
    assert s.count(a) == n, (a[:45], s.count(a))
    s = s.replace(a, b, n)
r('    _hc0 = _CARD_C.get(mint)', '    _hc0 = _CARD_C.get((mint, tf))')
r('    _hc = _CARD_C.get(mint)', '    _hc = _CARD_C.get((mint, tf))')
r('            _CARD_C[mint] = (time.time(), chart)', '            _CARD_C[(mint, tf)] = (time.time(), chart)')
t.write_text(s, encoding="utf-8")
print("tg ok")
c = pathlib.Path("services/chart.py"); q = c.read_text(encoding="utf-8")
def r2(a, b):
    global q
    assert q.count(a) == 1, (a[:45], q.count(a))
    q = q.replace(a, b, 1)
r2('        bw = max(5.0, min(step * 0.72, 30))', '        bw = max(5.0, min(step * 0.72, 34))')
r2('        bw = max(3.0, min(step * 0.72, 24))', '        bw = max(3.0, min(step * 0.72, 40))')
c.write_text(q, encoding="utf-8")
print("chart ok")
