p = "tg.py"
s = open(p).read()
if "def _omni_est" in s:
    raise SystemExit("already")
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
