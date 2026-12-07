import pathlib
c = pathlib.Path("services/chart.py"); s = c.read_text(encoding="utf-8")
def r(a, b):
    global s
    assert s.count(a) == 1, (a[:50], s.count(a))
    s = s.replace(a, b, 1)
r('    _real = [c for c in cs if not c.get("f")] or cs',
  '    _real = [c for c in cs if not c.get("f")\n             and float(c.get("h") or 0) != float(c.get("l") or 0)] or cs')
r('    thin = sum(1 for c in data if not c.get("f")) < 6',
  '    thin = sum(1 for c in data if not c.get("f")\n               and float(c.get("h") or 0) != float(c.get("l") or 0)) < 6')
r('        real = [c for c in data if not c.get("f")] or data',
  '        real = [c for c in data if not c.get("f")\n                and float(c.get("h") or 0) != float(c.get("l") or 0)] or data')
c.write_text(s, encoding="utf-8")
print("ok")
