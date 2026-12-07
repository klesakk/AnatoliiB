import pathlib
c = pathlib.Path("services/chart.py"); s = c.read_text(encoding="utf-8")
def r(a, b):
    global s
    assert s.count(a) == 1, (a[:45], s.count(a))
    s = s.replace(a, b, 1)
r('    if len(_real) >= 6:', '    if len(_real) >= 12:')
r('    thin = n < 3', '    thin = sum(1 for c in data if not c.get("f")) < 6')
c.write_text(s, encoding="utf-8")
print("ok")
