p = "/opt/pumprdr/services/chart.py"
s = open(p).read()
a = '''        keys = sorted(buckets)
        end = keys[-1]
        start = max(keys[0], end - (limit - 1) * st)'''
assert s.count(a) == 1
s = s.replace(a, '''        keys = sorted(buckets)
        end = max(keys[-1], int(time.time()) - int(time.time()) % st)
        start = end - (limit - 1) * st''')
open(p, "w").write(s)
print("patched")
