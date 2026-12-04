import pathlib

P = pathlib.Path("services/engines.py")
s = P.read_text(encoding="utf-8")
old = '''                        bal = _bal_cached(w["id"], w["address"])
                        amt = int(max(0, bal - RESERVE) * pct / 100)
                        return max(0, min(amt, _max_pos(c, cl["id"])))'''
assert s.count(old) == 1, "copy size"
s = s.replace(old, '''                        bal = _bal_cached(w["id"], w["address"])
                        res = min(RESERVE, bal // 4)
                        amt = int(max(0, bal - res) * pct / 100)
                        print("copy size", uid, "bal", bal, "res", res, "pct", pct,
                              "amt", amt, flush=True)
                        return max(0, min(amt, _max_pos(c, cl["id"])))''')
old2 = '''                if amt >= 5_000_000:
                    for mint in mints[:1]:
                        await _buy_ton(bot, cfg, uid, mint, amt, "копия")'''
assert s.count(old2) == 1, "copy threshold"
s = s.replace(old2, '''                if amt < 1_000_000:
                    print("copy skip amt", amt, flush=True)
                    continue
                for mint in mints[:3]:
                    await _buy_ton(bot, cfg, uid, mint, amt, "копия")''')
P.write_text(s, encoding="utf-8")
print("patched copy size")
