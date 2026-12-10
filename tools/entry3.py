import io
p = "services/chart.py"
s = io.open(p, encoding="utf-8").read()
a = '''            _ey = 0
            if entry_px > 0:
                if lo <= entry_px <= hi:
                    _ey = int(max(y0 + 22, min(y1 - 8, _y(entry_px))))
                    for gx in range(x0, x1, 18):
                        od.line([gx, _ey, gx + 9, _ey], fill=(255, 255, 255, 150), width=2)
                    _et = "вход %.8f" % entry_px
                    _ew = od.textlength(_et, font=_f(15, True)) + 18
                    od.rounded_rectangle([x0 + 8, _ey - 18, x0 + 8 + _ew, _ey + 2],
                                         radius=6, fill=(10, 14, 20, 225))
                    od.text((x0 + 17, _ey - 15), _et, font=_f(15, True), fill=(240, 244, 250))
                else:
                    el = ("вход %.8f ↑" if entry_px > hi else "вход %.8f ↓") % entry_px
                    tw3 = od.textlength(el, font=_f(15, True))
                    od.rounded_rectangle([x0 + 8, y0 + 6, x0 + 8 + tw3 + 18, y0 + 32],
                                         radius=6, fill=(10, 14, 20, 225))
                    od.text((x0 + 17, y0 + 9), el, font=_f(15, True), fill=(240, 244, 250))
'''
assert s.count(a) == 1, ("a", s.count(a))
b = '''            _ey = 0
            if entry_px > 0:
                _out = 1 if entry_px > hi else (-1 if entry_px < lo else 0)
                _ey = int(max(y0 + 22, min(y1 - 8, _y(entry_px))))
                for gx in range(x0, x1, 18):
                    od.line([gx, _ey, gx + 9, _ey], fill=(255, 255, 255, 150), width=2)
                _et = ("вход %.8f" % entry_px) + (" ↑" if _out > 0 else (" ↓" if _out < 0 else ""))
                _ew = od.textlength(_et, font=_f(15, True)) + 18
                od.rounded_rectangle([x0 + 8, _ey - 18, x0 + 8 + _ew, _ey + 2],
                                     radius=6, fill=(10, 14, 20, 225))
                od.text((x0 + 17, _ey - 15), _et, font=_f(15, True), fill=(240, 244, 250))
'''
s = s.replace(a, b, 1)
io.open(p, "w", encoding="utf-8").write(s)

p2 = "tg.py"
s2 = io.open(p2, encoding="utf-8").read()
c = "_stale = time.time() - _CHART_AT.get(pid, 0) >= 12\n"
assert s2.count(c) == 1, ("c", s2.count(c))
s2 = s2.replace(c, "_stale = time.time() - _CHART_AT.get(pid, 0) >= 45\n", 1)
d = "    if hit and time.time() - hit[0] < 10:\n        return hit[1]\n"
assert s2.count(d) == 1, ("d", s2.count(d))
s2 = s2.replace(d, "    if hit and time.time() - hit[0] < 30:\n        return hit[1]\n", 1)
e = "    if _hitm and time.time() - _hitm[0] < 90:\n"
assert s2.count(e) == 1, ("e", s2.count(e))
s2 = s2.replace(e, "    if _hitm and time.time() - _hitm[0] < 60:\n", 1)
io.open(p2, "w", encoding="utf-8").write(s2)
print("ok")
