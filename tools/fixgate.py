import pathlib
p = pathlib.Path("services/chart.py"); s = p.read_text(encoding="utf-8")
a = "    if isinstance(chart, (list, tuple)) and (chart or (entry_px > 0 and price_px > 0)):"
b = ("    if not isinstance(chart, (list, tuple)):\n"
     "        chart = []\n"
     "    if chart or (entry_px > 0 and price_px > 0):")
assert s.count(a) == 1, s.count(a)
p.write_text(s.replace(a, b, 1), encoding="utf-8")
print("ok")
