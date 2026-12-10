p = "services/ton_trading.py"
s = open(p).read()

old = '''    if not out:
        pool = dedust_pool(mint)
        if pool:
            try:
                r = requests.get("https://toncenter.com/api/v3/transactions",
                                 params={"account": pool, "limit": 40}, timeout=20)
                cnt = {}
                for t in (r.json() or {}).get("transactions") or []:
                    src = ((t.get("in_msg") or {}).get("source") or "").upper()
                    if not src or src == DEDUST_ROUTER.upper():
                        continue
                    cnt[src] = cnt.get(src, 0) + 1
                if cnt:
                    best = sorted(cnt.items(), key=lambda x: -x[1])[0][0]
                    out = ton.addr_friendly(best)
            except Exception:
                out = ""
'''
assert s.count(old) == 1
new = '''    for _a in range(2):
        if out:
            break
        pool = dedust_pool(mint)
        if not pool:
            time.sleep(0.4)
            continue
        try:
            r = requests.get("https://toncenter.com/api/v3/transactions",
                             params={"account": pool, "limit": 60}, timeout=20)
            cnt = {}
            for t in (r.json() or {}).get("transactions") or []:
                src = ((t.get("in_msg") or {}).get("source") or "").upper()
                if not src or src == DEDUST_ROUTER.upper():
                    continue
                cnt[src] = cnt.get(src, 0) + 1
            if cnt:
                best = sorted(cnt.items(), key=lambda x: -x[1])[0][0]
                out = ton.addr_friendly(best)
        except Exception:
            out = ""
        time.sleep(0.4)
'''
s = s.replace(old, new)

old = "    _DD_VAULT[mint] = (time.time(), out)"
assert s.count(old) == 1
s = s.replace(old, "    _DD_VAULT[mint] = (time.time() if out else time.time() - 840, out)")

old = '''    if _v0 == "dedust":
        return sell_dedust(conn, cfg, wallet_id, mint, amount_raw, slip_bps)
'''
assert s.count(old) == 1
s = s.replace(old, '''    if _v0 == "dedust":
        try:
            return sell_dedust(conn, cfg, wallet_id, mint, amount_raw, slip_bps)
        except SwapError as _ve:
            if "вольта" not in str(_ve):
                raise
            return sell_omni(conn, cfg, wallet_id, mint, amount_raw, slip_bps)
''')
open(p, "w").write(s)
print("patched")
