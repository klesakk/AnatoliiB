import pathlib
p = pathlib.Path("tg.py"); s = p.read_text(encoding="utf-8")
a = """                if len(_s0) > len(data):
                    data = _s0
"""
b = """                if len(_s0) > len(data):
                    data = _s0
                if len(data) < 4 and pool:
                    for _alt in ("1", "5"):
                        if str(_alt) == str(tf):
                            continue
                        try:
                            _d2 = await asyncio.wait_for(
                                asyncio.to_thread(CH.candles, pool, _alt, 90, "ton"), 5.0)
                        except Exception:
                            _d2 = []
                        if len(_d2) > len(data):
                            data = _d2
                        if len(data) >= 4:
                            break
"""
assert s.count(a) == 1, s.count(a)
p.write_text(s.replace(a, b, 1), encoding="utf-8")
print("tg ok")
