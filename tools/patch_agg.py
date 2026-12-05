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
b = '''    if data and len(data) < 40 and tf != "1":
        _sub = {"5": "1", "15": "5", "60": "15", "240": "60", "D": "240"}.get(tf)
        _k = {"5": 5, "15": 3, "60": 4, "240": 4, "D": 6}.get(tf, 3)
        try:
            if _sub:
                _b = _fetch(pool, _sub, limit * _k, net)
                if _b and len(_b) > len(data):
                    data = _agg(_b, _k)[-limit:]
        except Exception:
            pass'''
assert s.count(a) == 1, s.count(a)
p.write_text(s.replace(a, b), encoding="utf-8")
print("written")
