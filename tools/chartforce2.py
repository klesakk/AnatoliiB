"""Skip the expensive sub-fetch once a forced series exists; shorter retries."""
p = "/opt/pumprdr/services/chart.py"
s = open(p).read()

a = '''        else:
            base_f = _fetch(pool, forced[0], 1000, net)
            if base_f:
                data = _agg(base_f, forced[1])[-limit:]'''
assert s.count(a) == 1, ("force", s.count(a))
s = s.replace(a, '''        else:
            base_f = _fetch(pool, forced[0], 300, net)
            if base_f:
                data = _agg(base_f, forced[1])[-limit:]''')

a = '''    if len(data) < 24 and net == "ton":'''
assert s.count(a) == 1, ("sm", s.count(a))
s = s.replace(a, '''    if len(data) < 24 and net == "ton" and not (forced and data):''')

a = '''    if len(data) < _MIN_OK:
        sub = _SUB_TF.get(tf)'''
assert s.count(a) == 1, ("sub", s.count(a))
s = s.replace(a, '''    if len(data) < _MIN_OK and not (forced and data):
        sub = _SUB_TF.get(tf)''')

a = '''    if len(data) < 12 and net == "ton":
        base = _ton_candles(pool, "1", 500, pages=4)'''
assert s.count(a) == 1, ("ton", s.count(a))
s = s.replace(a, '''    if len(data) < 12 and net == "ton" and not (forced and data):
        base = _ton_candles(pool, "1", 500, pages=4)''')

a = "    limit = min(int(limit), 1000)\n    url = BASE.format(net, pool, unit)"
assert s.count(a) == 1, ("lim", s.count(a))
s = s.replace(a, "    limit = min(int(limit), 1000)\n    if net == \"ton\":\n        tries = min(tries, 2)\n    url = BASE.format(net, pool, unit)")

a = "                time.sleep(1.2 * (i + 1))"
assert s.count(a) == 1, ("sleep", s.count(a))
s = s.replace(a, "                time.sleep(0.6 * (i + 1))")

open(p, "w").write(s)
print("patched")
