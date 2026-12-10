import io
p = "services/chart.py"
s = io.open(p, encoding="utf-8").read()
a = "        _cndl = len(_bars) >= 12\n"
assert s.count(a) == 1, ("a", s.count(a))
s = s.replace(a, "        _cndl = False\n", 1)
io.open(p, "w", encoding="utf-8").write(s)

p2 = "tg.py"
s2 = io.open(p2, encoding="utf-8").read()
b = '''                                            0.0, 0.0,
                                            None, m["dur"], "", info,
'''
assert s2.count(b) == 1, ("b", s2.count(b))
s2 = s2.replace(b, '''                                            m["entry_ton"], m["px_ton"],
                                            m["ohlc"], m["dur"], "", info,
''', 1)
c = '''    for p in part:
        hit = _PNLC.get(p["id"])
        if hit and time.time() - hit[0] < 180:
            _vals.append(((p["spent_lamports"] or 0) / LAMPORTS, hit[1], hit[2]))
        else:
            _vals.append(((p["spent_lamports"] or 0) / LAMPORTS, "", 0.0))
            _need = True
'''
assert s2.count(c) == 1, ("c", s2.count(c))
s2 = s2.replace(c, '''    for p in part:
        hit = _PNLC.get(p["id"])
        if hit:
            _vals.append(((p["spent_lamports"] or 0) / LAMPORTS, hit[1], hit[2]))
            if time.time() - hit[0] >= 30:
                _need = True
        else:
            _vals.append(((p["spent_lamports"] or 0) / LAMPORTS, "", 0.0))
            _need = True
''', 1)
io.open(p2, "w", encoding="utf-8").write(s2)
print("ok")
