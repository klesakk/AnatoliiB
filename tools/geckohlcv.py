import io
p = "services/chart.py"
s = io.open(p, encoding="utf-8").read()
if "_gt_ohlcv" not in s:
    a = 'def _ton_candles(pool: str, tf: str = "15", limit: int = 80, pages: int = 2) -> list:\n'
    assert s.count(a) == 1, ("a", s.count(a))
    helper = '''_GTF = {"1": ("minute", 1), "5": ("minute", 5), "15": ("minute", 15),
        "60": ("hour", 1), "240": ("hour", 4), "D": ("day", 1)}


def _gt_ohlcv(pool: str, tf: str, limit: int = 100) -> list:
    """Dense OHLCV from GeckoTerminal for pool tokens; [] when unavailable."""
    u = _GTF.get(tf)
    if not u:
        return []
    try:
        r = requests.get("https://api.geckoterminal.com/api/v2/networks/ton/pools/%s/ohlcv/%s"
                         % (pool, u[0]),
                         params={"aggregate": u[1], "limit": min(limit, 100), "currency": "usd"},
                         timeout=8, headers={"Accept": "application/json", **_hdr()})
        if r.status_code != 200:
            return []
        lst = (((r.json() or {}).get("data") or {}).get("attributes") or {}).get("ohlcv_list") or []
    except Exception:
        return []
    out = []
    for c in reversed(lst):
        try:
            out.append({"t": int(c[0]), "o": float(c[1]), "h": float(c[2]),
                        "l": float(c[3]), "c": float(c[4]), "v": float(c[5] or 0)})
        except Exception:
            continue
    return out


'''
    s = s.replace(a, helper + a, 1)
    b = 'def _ton_candles(pool: str, tf: str = "15", limit: int = 80, pages: int = 2) -> list:\n    ev = []\n'
    assert s.count(b) == 1, ("b", s.count(b))
    s = s.replace(b, 'def _ton_candles(pool: str, tf: str = "15", limit: int = 80, pages: int = 2) -> list:\n    _g = _gt_ohlcv(pool, tf, limit)\n    if _g:\n        return _g\n    ev = []\n', 1)
io.open(p, "w", encoding="utf-8").write(s)
print("ok")
