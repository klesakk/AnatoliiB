from pathlib import Path
p = Path("services/chart.py")
s = p.read_text(encoding="utf-8")

a0 = '_MAP = {"5": ("minute", 5), "15": ("minute", 15), "60": ("hour", 1), "240": ("hour", 4)}'
b0 = '_MAP = {"1": ("minute", 1), "5": ("minute", 5), "15": ("minute", 15), "60": ("hour", 1), "240": ("hour", 4)}'
assert s.count(a0) == 1, s.count(a0)
s = s.replace(a0, b0)

a = '''    if data and len(data) < 12 and tf in ("240", "D"):
        _sub = "60" if tf == "240" else "240"
        _k = 4 if tf == "240" else 6
        try:
            _b = _fetch(pool, _sub, limit * _k, net)
            if _b:
                data = _agg(_b, _k)[-limit:]
        except Exception:
            pass'''
b = '''    if len(data) < 40 and tf in ("60", "240", "D"):
        _sub, _k = {"60": ("15", 4), "240": ("15", 16), "D": ("60", 24)}[tf]
        try:
            _b = _fetch(pool, _sub, min(limit * _k, 1000), net)
            if len(_b) > len(data):
                data = _agg(_b, _k)[-limit:]
        except Exception:
            pass'''
assert s.count(a) == 1, s.count(a)
p.write_text(s.replace(a, b), encoding="utf-8")
print("written")
