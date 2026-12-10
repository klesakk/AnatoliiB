p = "/opt/pumprdr/services/chart.py"
s = open(p).read()
a = """        end = keys[-1]
        start = max(keys[0], end - (limit - 1) * st)"""
print("full", s.count(a))
if s.count(a) == 1:
    s = s.replace(a, """        end = max(keys[-1], int(time.time()) - int(time.time()) % st)
        start = end - (limit - 1) * st""")
else:
    b = "        end = keys[-1]"
    print("short", s.count(b))
    assert s.count(b) == 1
    s = s.replace(b, "        end = max(keys[-1], int(time.time()) - int(time.time()) % st)")
    c = "        start = max(keys[0], end - (limit - 1) * st)"
    print("start", s.count(c))
    assert s.count(c) == 1
    s = s.replace(c, "        start = end - (limit - 1) * st")
open(p, "w").write(s)
print("patched")
