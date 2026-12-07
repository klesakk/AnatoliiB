import pathlib
c = pathlib.Path("services/chart.py"); s = c.read_text(encoding="utf-8")
def r(a, b, n=1):
    global s
    assert s.count(a) == n, (a[:45], s.count(a))
    s = s.replace(a, b, n)
r("            if hi - lo <= (hi or 1.0) * 0.004:\n                _mid = ((hi + lo) / 2.0) or (hi or 1.0)\n                _p = _mid * 0.02",
  "            if hi - lo <= (hi or 1.0) * 0.0012:\n                _mid = ((hi + lo) / 2.0) or (hi or 1.0)\n                _p = _mid * 0.0022")
r("        if hi - lo <= (hi or 1.0) * 0.004:\n            _p = (hi or 1.0) * 0.01",
  "        if hi - lo <= (hi or 1.0) * 0.0012:\n            _p = (hi or 1.0) * 0.0022")
c.write_text(s, encoding="utf-8")
print("ok")
