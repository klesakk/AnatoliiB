p = "tg.py"
s = open(p).read()

old = '''    try:
        if chain == "ton":
            pv = await asyncio.to_thread(TT.quote_buy, mint, lamports, sl)
            out_tokens = pv["ask_units"] / (10 ** dec)
            impact = 0.0
            route = "ston.fi"
        else:'''
assert s.count(old) == 1
new = '''    try:
        if chain == "ton":
            _vn = await asyncio.to_thread(TT._venue, mint)
            if _vn == "dedust":
                _pool = await asyncio.to_thread(TT.dedust_pool, mint)
                _raw = await asyncio.to_thread(TT._dd_quote, _pool, mint, "", lamports)
                out_tokens = _raw / (10 ** dec)
                impact = 0.0
                route = "dedust"
            elif _vn == "omni":
                out_tokens = await asyncio.to_thread(_omni_est, mint, lamports, dec)
                impact = 0.0
                route = "агрегатор"
                if out_tokens <= 0:
                    pv = await asyncio.to_thread(TT.quote_buy, mint, lamports, sl)
                    out_tokens = pv["ask_units"] / (10 ** dec)
                    route = "ston.fi"
            else:
                pv = await asyncio.to_thread(TT.quote_buy, mint, lamports, sl)
                out_tokens = pv["ask_units"] / (10 ** dec)
                impact = 0.0
                route = "ston.fi"
        else:'''
s = s.replace(old, new)

if "_omni_est" not in s.split("def _omni_est")[0]:
    s = s.rstrip("\n") + '''


def _omni_est(mint: str, lamports: int, dec: int) -> float:
    """Approximate token amount for the aggregator route from the dex price."""
    best = 0.0
    try:
        r = requests.get("https://api.dexscreener.com/latest/dex/tokens/%s" % mint,
                         timeout=8)
        for p in (r.json() or {}).get("pairs") or []:
            pn = float(p.get("priceNative") or 0)
            if pn > 0:
                best = max(best, pn)
    except Exception:
        best = 0.0
    if best <= 0:
        return 0.0
    return (lamports / 1e9) / best * 0.97
'''
open(p, "w").write(s)
print("patched")
