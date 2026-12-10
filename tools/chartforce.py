"""Aggregate forced timeframes from the cached sub-series before fetching."""
p = "/opt/pumprdr/services/chart.py"
s = open(p).read()

a = '''    data = []
    forced = _FORCE.get(tf)
    if forced:
        base_f = _fetch(pool, forced[0], 1000, net)
        if base_f:
            data = _agg(base_f, forced[1])[-limit:]'''
assert s.count(a) == 1, s.count(a)
s = s.replace(a, '''    data = []
    forced = _FORCE.get(tf)
    if forced:
        _sb, _sba = _disk_get(net, pool, forced[0])
        if len(_sb) >= 12:
            data = _agg(_sb, forced[1])[-limit:]
            if _sba > 45:
                threading.Thread(target=_bg_refresh, args=(pool, forced[0], 300, net),
                                 daemon=True).start()
        else:
            base_f = _fetch(pool, forced[0], 1000, net)
            if base_f:
                data = _agg(base_f, forced[1])[-limit:]''')
open(p, "w").write(s)
print("patched")
