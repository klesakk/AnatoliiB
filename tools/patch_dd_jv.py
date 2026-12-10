p = "services/ton_trading.py"
s = open(p).read()

old = '''def _dd_jetton_vault(mint: str) -> str:
    hit = _DD_VAULT.get(mint)
    if hit and time.time() - hit[0] < 900:
        return hit[1]
    out = ""
    try:
        out = _dd_addr(run_get_args(DEDUST_FACTORY, "get_vault_address", [_dd_asset(mint)]))
    except Exception:
        out = ""
    if len(_DD_VAULT) > 300:'''
assert s.count(old) == 1

new = '''def _dd_jetton_vault(mint: str) -> str:
    hit = _DD_VAULT.get(mint)
    if hit and time.time() - hit[0] < 900:
        return hit[1]
    out = ""
    try:
        out = _dd_addr(run_get_args(DEDUST_FACTORY, "get_vault_address", [_dd_asset(mint)]))
    except Exception:
        out = ""
    if not out:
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
    if len(_DD_VAULT) > 300:'''
s = s.replace(old, new)
open(p, "w").write(s)
print("patched")
