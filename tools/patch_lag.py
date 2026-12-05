import pathlib

p = pathlib.Path("/opt/pumprdr/services/ton_trading.py")
s = p.read_text(encoding="utf-8")
old = '''            try:
                got = token_balance(row["address"], mint) - base
                fails = 0
            except Exception:
                fails += 1
            if os.environ.get("TT_DEBUG"):'''
new = '''            try:
                got = token_balance(row["address"], mint) - base
                fails = 0
            except Exception:
                fails += 1
            if got <= 0:
                try:
                    _m = ton.addr_friendly(mint)
                    for _j in ton.jettons(row["address"]):
                        if ton.addr_friendly(_j["mint"]) == _m:
                            _alt = int(_j["amount"]) - base
                            if _alt > got:
                                got = _alt
                            break
                except Exception:
                    pass
            if os.environ.get("TT_DEBUG"):'''
assert s.count(old) == 1
s = s.replace(old, new)
assert s.count("    if not _wait_tokens(20):") == 1
s = s.replace("    if not _wait_tokens(20):", "    if not _wait_tokens(12):")
assert s.count("        _wait_tokens(8, 1.5, 1.5)") == 1
s = s.replace("        _wait_tokens(8, 1.5, 1.5)", "        _wait_tokens(10, 1.5, 1.5)")
p.write_text(s, encoding="utf-8")

e = pathlib.Path("/opt/pumprdr/services/engines.py")
t = e.read_text(encoding="utf-8")
o2 = '''        for _ in range(12):
            time.sleep(2)
            try:
                v = TT.token_balance(addr, mint) - base
            except Exception:
                continue
            if v > 0:
                return v
        return 0'''
n2 = '''        for _ in range(30):
            time.sleep(2)
            try:
                v = TT.token_balance(addr, mint) - base
            except Exception:
                v = 0
            if v <= 0:
                try:
                    _m = ton.addr_friendly(mint)
                    for _j in ton.jettons(addr):
                        if ton.addr_friendly(_j["mint"]) == _m:
                            _alt = int(_j["amount"]) - base
                            if _alt > v:
                                v = _alt
                            break
                except Exception:
                    pass
            if v > 0:
                return v
        return 0'''
assert t.count(o2) == 1
t = t.replace(o2, n2)
e.write_text(t, encoding="utf-8")
print("ok")
