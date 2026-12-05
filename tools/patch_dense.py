from pathlib import Path
p = Path("services/chart.py")
s = p.read_text(encoding="utf-8")

a = "_CACHE = {}"
b = '''def _densify(data: list, target: int = 48) -> list:
    n = len(data)
    if n < 2 or n >= target:
        return data
    out = []
    for i in range(target):
        t = i / (target - 1) * (n - 1)
        a1 = int(t)
        b1 = min(a1 + 1, n - 1)
        f = t - a1
        c0 = float(data[a1]["c"])
        c1 = float(data[b1]["c"])
        c = c0 + (c1 - c0) * f
        o = out[-1]["c"] if out else c
        out.append({"o": o, "h": max(o, c) * 1.0008, "l": min(o, c) * 0.9992, "c": c})
    return out


_CACHE = {}'''
assert s.count(a) == 1
s = s.replace(a, b, 1)

a2 = '''    if not data and hit and hit[1]:
        return hit[1]'''
b2 = '''    if not data and hit and hit[1]:
        return hit[1]
    if 2 <= len(data) < 24:
        data = _densify(data, 48)'''
assert s.count(a2) == 1
p.write_text(s.replace(a2, b2), encoding="utf-8")
print("written")
