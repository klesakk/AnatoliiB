p = "services/chart.py"
s = open(p).read()
old = '''        hi = max(_vals)
        lo = min(_vals)
'''
assert s.count(old) == 1
s = s.replace(old, '''        hi = max(_vals)
        lo = min(_vals)
        if _a > 0:
            hi = max(hi, _a)
            lo = min(lo, _a)
''')
old = '''            lo = min(min(vals), _a or min(vals))
            hi = max(max(vals), _b or max(vals))'''
assert s.count(old) == 1
s = s.replace(old, '''            lo = min(min(vals), _a or min(vals), _b or min(vals))
            hi = max(max(vals), _a or max(vals), _b or max(vals))''')
open(p, "w").write(s)
print("patched")
