p = "services/ton_trading.py"
s = open(p).read()

old = '''    _in = _dd_in(row["address"], t0)
    if _in > 0:
        got = _in
'''
assert s.count(old) == 2, s.count(old)
s = s.replace(old, '''    _in = 0
    for _k in range(6):
        _in = _dd_in(row["address"], t0)
        if _in > 0:
            break
        time.sleep(0.8)
    if _in > 0:
        got = _in
''')

old = '''def _venue(mint: str) -> str:'''
assert s.count(old) == 1
s = s.replace(old, '''def _dd_pair(mint: str) -> str:
    """Any dedust pair for the mint, even if reserves are unreadable."""
    try:
        r = requests.get("https://api.dexscreener.com/latest/dex/tokens/%s" % mint,
                         timeout=10)
        for x in (r.json() or {}).get("pairs") or []:
            if (x.get("dexId") or "") == "dedust" and x.get("pairAddress"):
                return x["pairAddress"]
    except Exception:
        pass
    return ""


def _venue(mint: str) -> str:''')

old = '''    try:
        if dedust_pool(mint):
            if len(_VENUE) > 500:
                _VENUE.clear()
            _VENUE[mint] = (time.time(), "dedust")
            return "dedust"
    except Exception:
        pass
'''
assert s.count(old) == 1
s = s.replace(old, old + '''    try:
        if _dd_pair(mint):
            if len(_VENUE) > 500:
                _VENUE.clear()
            _VENUE[mint] = (time.time(), "omni")
            return "omni"
    except Exception:
        pass
''')

old = '''    if _v0 == "dedust":
        return sell_dedust(conn, cfg, wallet_id, mint, amount_raw, slip_bps)
'''
assert s.count(old) == 1
s = s.replace(old, old + '''    if _v0 == "omni":
        return sell_omni(conn, cfg, wallet_id, mint, amount_raw, slip_bps)
''')
open(p, "w").write(s)
print("patched")
