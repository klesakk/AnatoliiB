from pathlib import Path
p = Path("services/chart.py")
s = p.read_text(encoding="utf-8")
a = '    if data and len(data) < 40 and tf != "1":'
b = '    if len(data) < 40 and tf != "1":'
assert s.count(a) == 1, s.count(a)
p.write_text(s.replace(a, b), encoding="utf-8")
print("written")
