from pathlib import Path
p = Path("services/chart.py")
s = p.read_text(encoding="utf-8")
a = '{"60": ("15", 4), "240": ("15", 16), "D": ("60", 24)}[tf]'
b = '{"60": ("15", 4), "240": ("15", 16), "D": ("240", 6)}[tf]'
assert s.count(a) == 1, s.count(a)
p.write_text(s.replace(a, b), encoding="utf-8")
print("written")
