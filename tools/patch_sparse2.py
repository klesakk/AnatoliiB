import pathlib

P = pathlib.Path("services/chart.py")
s = P.read_text(encoding="utf-8")

old = '''    if n < 6:
        bw = max(6.0, min(step * 0.38, 26.0))'''
assert s.count(old) == 1, "bw"
s = s.replace(old, '''    off = step / 2
    if n < 6:
        step = (right - left) / max(n - 1, 1)
        off = 0.0
        bw = max(8.0, min(step * 0.26, 26.0))''')

old = '''        cx = left + i2 * step + step / 2'''
assert s.count(old) == 1, "cx"
s = s.replace(old, '''        cx = left + i2 * step + off''')

old = '''        t, b = y(max(c["o"], c["c"])), y(min(c["o"], c["c"]))
        d.rounded_rectangle([cx - bw / 2, t, cx + bw / 2, max(b, t + 2)], 2, fill=col)'''
assert s.count(old) == 1, "body"
s = s.replace(old, '''        t, b = y(max(c["o"], c["c"])), y(min(c["o"], c["c"]))
        if n < 6:
            mid = (t + b) / 2
            d.rounded_rectangle([cx - bw / 2, mid - 8, cx + bw / 2, mid + 8], 3, fill=col)
        else:
            d.rounded_rectangle([cx - bw / 2, t, cx + bw / 2, max(b, t + 2)], 2, fill=col)''')

old = '''        pts.append((left + i2 * step + step / 2, y(sum(seg) / len(seg))))'''
assert s.count(old) == 1, "pts"
s = s.replace(old, '''        pts.append((left + i2 * step + off, y(sum(seg) / len(seg))))''')

old = '''    if len(pts) > 1:
        d.line(pts, fill=accent_d, width=5, joint="curve")
        d.line(pts, fill=accent, width=2, joint="curve")'''
assert s.count(old) == 1, "line"
s = s.replace(old, '''    if len(pts) > 1:
        d.line(pts, fill=accent_d, width=5, joint="curve")
        d.line(pts, fill=accent, width=2, joint="curve")
    if n < 6:
        for px0, py0 in pts:
            d.ellipse([px0 - 5, py0 - 5, px0 + 5, py0 + 5], fill=accent)''')

P.write_text(s, encoding="utf-8")
print("patched sparse2")
