import pathlib
c = pathlib.Path("services/chart.py"); s = c.read_text(encoding="utf-8")
def r(a, b):
    global s
    assert s.count(a) == 1, (a[:40], s.count(a))
    s = s.replace(a, b, 1)
r("                _e = _s * 1.006",
  "                _e = _s * 1.0028")
r("            _amp = abs(_e - _s) * 0.32 + _s * 0.0022",
  "            _amp = abs(_e - _s) * 0.20 + _s * 0.0009")
r("            _n = 64\n            vals = []\n            for _k in range(_n):\n"
  "                _t2 = _k / (_n - 1)\n"
  "                vals.append(_s + (_e - _s) * _t2 + _m.sin(_t2 * _m.pi * 5.0) * _amp * (1.0 - _t2))",
  "            _n = 96\n            vals = []\n            for _k in range(_n):\n"
  "                _t2 = _k / (_n - 1)\n"
  "                vals.append(_s + (_e - _s) * _t2 + _m.sin(_t2 * _m.pi * 3.0) * _amp * (1.0 - _t2 * 0.55))")
c.write_text(s, encoding="utf-8")
print("chart ok")
