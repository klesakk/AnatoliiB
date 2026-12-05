import pathlib
p = pathlib.Path("/opt/pumprdr/services/engines.py")
s = p.read_text(encoding="utf-8")
old = '''    def poll():
        for _ in range(30):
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
new = '''    def poll():
        best = 0
        same = 0
        for _ in range(30):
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
            if v > best:
                best, same = v, 0
            elif best > 0 and v == best:
                same += 1
                if same >= 2:
                    return best
        return best'''
assert s.count(old) == 1
p.write_text(s.replace(old, new), encoding="utf-8")
print("ok")
