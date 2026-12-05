import pathlib
p = pathlib.Path("/opt/pumprdr/tg.py")
s = p.read_text(encoding="utf-8")

a1 = '''                        try:
                            _px = float(await asyncio.to_thread(ton.price_usd))
                        except Exception:
                            _px = 0.0
                        _cap = (f"{em('drop', '💧')} <b>+{_d:.4f} TON</b>"
                                + (f" · ≈${_d * _px:,.2f}" if _px else "")'''
n1 = '''                        try:
                            _px = float(await asyncio.to_thread(ton.price_usd))
                        except Exception:
                            _px = 0.0
                        _amt = (_v / 10 ** 9) if _v else _d
                        _cap = (f"{em('drop', '💧')} <b>+{_amt:.4f} TON</b>"
                                + (f" · ≈${_amt * _px:,.2f}" if _px else "")'''
assert s.count(a1) == 1
s = s.replace(a1, n1)

a2 = '''                        if _d >= 1.0 and not _dup("ton:%s:%.4f" % (addr, cur)):
                            try:
                                await notify_admins(
                                    bot, f"{em('coin','🪙')} <b>крупное пополнение</b>\\n"
                                         f"+{_d:.4f} TON\\n"'''
n2 = '''                        _fresh = (not _dup("ev:" + _ev, 3600)) if _ev else (
                            not _dup("ton:%s:%.4f" % (addr, cur)))
                        if _amt >= 1.0 and _fresh:
                            try:
                                await notify_admins(
                                    bot, f"{em('coin','🪙')} <b>крупное пополнение</b>\\n"
                                         f"+{_amt:.4f} TON\\n"'''
assert s.count(a2) == 1
s = s.replace(a2, n2)
p.write_text(s, encoding="utf-8")
print("ok")
