import pathlib
c = pathlib.Path("services/chart.py"); s = c.read_text(encoding="utf-8")
a = "    if isinstance(chart, (list, tuple)) and len(chart) > 0:"
assert s.count(a) == 1
c.write_text(s.replace(a, "    if isinstance(chart, (list, tuple)):", 1), encoding="utf-8")
print("guard ok")
