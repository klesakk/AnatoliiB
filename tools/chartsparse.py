"""Sparse: narrow bodies plus line; forced tf reads cache before network."""
c = "/opt/pumprdr/services/chart.py"
s = open(c).read()

a = '''    data = []
    forced = _FORCE.get(tf)
    if forced:
        base_f = _fetch(pool, forced[0], 1000, net)
        if base_f:
            data = _agg(base_f, forced[1])[-limit:]'''
assert s.count(a) == 1, ("force", s.count(a))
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

a = "        bw = max(3.0, min(step * 0.72, 40))"
assert s.count(a) == 1, ("bw", s.count(a))
s = s.replace(a, "        bw = (max(2.0, min(step * 0.30, 10)) if _n <= 4\n"
                 "              else max(3.0, min(step * 0.72, 40)))")

a = '''        img = Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")
        d = ImageDraw.Draw(img)
        if _a > 0:'''
assert s.count(a) == 1, ("line", s.count(a))
s = s.replace(a, '''        img = Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")
        d = ImageDraw.Draw(img)
        if _n <= 4:
            _cl = [(xs[_i4], _y(float(_c4["c"]))) for _i4, _c4 in enumerate(_real)]
            if len(_cl) > 1:
                d.line(_cl, fill=acc, width=3, joint="curve")
        if _a > 0:''')
open(c, "w").write(s)
print("patched")
