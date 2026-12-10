import io
p = "tg.py"
s = io.open(p, encoding="utf-8").read()
a = '''            path = await asyncio.to_thread(CH.pos_png, m["pnl"], m["spent"], m["tok"], unit_of("ton"),
                                            m["sym"], sig, m["name"], m["img"],
                                            m["entry_ton"], m["px_ton"],
'''
assert s.count(a) == 1, ("a", s.count(a))
b = '''            _en0 = float(m["entry_ton"] or 0)
            if _en0 <= 0 and m.get("entry") and m.get("usd"):
                _en0 = float(m["entry"]) / float(m["usd"])
            path = await asyncio.to_thread(CH.pos_png, m["pnl"], m["spent"], m["tok"], unit_of("ton"),
                                            m["sym"], sig, m["name"], m["img"],
                                            _en0, m["px_ton"],
'''
s = s.replace(a, b, 1)
c = '''    if _pxt <= 0 and ohlc:
        try:
            _pxt = float(ohlc[-1].get("c") or 0)
        except Exception:
            _pxt = 0.0
'''
assert s.count(c) == 1, ("c", s.count(c))
d = '''    if _pxt <= 0:
        try:
            if ohlc:
                _pxt = float(ohlc[-1].get("c") or 0)
            elif closes:
                _pxt = float(closes[-1])
        except Exception:
            _pxt = 0.0
'''
s = s.replace(c, d, 1)
io.open(p, "w", encoding="utf-8").write(s)
print("ok")
