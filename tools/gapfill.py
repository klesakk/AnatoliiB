import io
p = "services/chart.py"
s = io.open(p, encoding="utf-8").read()
a = '''        out = []
        prev = 0.0
        for b in sorted(buckets):
            o, h, l, c, v = buckets[b]
            if prev:
                o = prev
            prev = c
            out.append({"t": b, "o": o, "h": max(h, o), "l": min(l, o), "c": c, "v": v})
        return out
'''
assert s.count(a) == 1, ("a", s.count(a))
b = '''        if not buckets:
            return []
        keys = sorted(buckets)
        end = keys[-1]
        start = max(keys[0], end - (limit - 1) * st)
        out = []
        prev = 0.0
        b = start
        while b <= end:
            row = buckets.get(b)
            if row is None:
                p0 = prev or 0.0
                out.append({"t": b, "o": p0, "h": p0, "l": p0, "c": p0, "v": 0.0, "f": 1})
            else:
                o, h, l, c, v = row
                if prev:
                    o = prev
                prev = c
                out.append({"t": b, "o": o, "h": max(h, o), "l": min(l, o), "c": c, "v": v})
            b += st
        return out
'''
s = s.replace(a, b, 1)
c = '''        real = [c for c in data if not c.get("f")
                and float(c.get("h") or 0) != float(c.get("l") or 0)] or data
'''
assert s.count(c) == 1, ("c", s.count(c))
s = s.replace(c, '        real = [c for c in data if float(c.get("h") or 0) > 0] or data\n', 1)
io.open(p, "w", encoding="utf-8").write(s)
print("ok")
