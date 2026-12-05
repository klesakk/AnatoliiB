from pathlib import Path
p = Path("services/chart.py")
s = p.read_text(encoding="utf-8")
a = '_MAP = {"1": ("minute", 1), "5": ("minute", 5), "15": ("minute", 15), "60": ("hour", 1), "240": ("hour", 4)}'
b = '_MAP = {"1": ("minute", 1), "5": ("minute", 5), "15": ("minute", 15), "60": ("hour", 1), "240": ("hour", 4), "D": ("day", 1)}'
assert s.count(a) == 1, s.count(a)
p.write_text(s.replace(a, b), encoding="utf-8")
print("written")
