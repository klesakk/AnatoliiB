from pathlib import Path
p = Path("services/tokeninfo.py")
s = p.read_text(encoding="utf-8")

def sub(a, b, name):
    global s
    assert s.count(a) == 1, (name, s.count(a))
    s = s.replace(a, b)

sub('''            out[mint] = {
                "mint": mint,
                "symbol": (nm.split(" / ")[0].strip() or "?"),
                "name": nm.replace(" / ", " \u00b7 "),
                "chain": net,
                "liq": _f(at.get("reserve_in_usd")),
                "fdv": _f(at.get("fdv_usd")),
                "vol": _f((at.get("volume_usd") or {}).get("h24")),
                "price": at.get("base_token_price_usd") or "?",
                "chg24": _f((at.get("price_change_percentage") or {}).get("h24")),
                "icon": "",
                "pair": it,
            }''',
'''            _sym = nm.split(" / ")[0].strip() or "?"
            _pr = dict(it)
            _pr.setdefault("priceUsd", at.get("base_token_price_usd"))
            _pr.setdefault("marketCap", at.get("fdv_usd") or at.get("market_cap_usd"))
            _pr.setdefault("fdv", at.get("fdv_usd"))
            _pr.setdefault("liquidity", {"usd": at.get("reserve_in_usd")})
            _pr.setdefault("volume", {"h24": (at.get("volume_usd") or {}).get("h24")})
            _pr.setdefault("priceChange",
                           {"h24": (at.get("price_change_percentage") or {}).get("h24")})
            _pr.setdefault("baseToken", {"address": mint, "symbol": _sym, "name": nm})
            out[mint] = {
                "mint": mint,
                "symbol": _sym,
                "name": nm.replace(" / ", " \u00b7 "),
                "chain": net,
                "liq": _f(at.get("reserve_in_usd")),
                "fdv": _f(at.get("fdv_usd")),
                "vol": _f((at.get("volume_usd") or {}).get("h24")),
                "price": at.get("base_token_price_usd") or "?",
                "chg24": _f((at.get("price_change_percentage") or {}).get("h24")),
                "icon": "",
                "pair": _pr,
            }''', "pair norm")

sub('''    if not out:
        return _search_ds(q, limit, want)''',
'''    if not out:
        if want != "solana":
            ql0 = q.lower()
            alt = [x for x in _assets() if ql0 in (x["symbol"] + " " + x["name"]).lower()]
            if alt:
                alt.sort(key=lambda x: (_rank(x, q), -x["liq"]))
                return alt[:limit]
        return _search_ds(q, limit, want)''', "ton fallback")

sub('''

def search(q: str, limit: int = 8, chain: str = "") -> list:
    q = (q or "").strip()
    if not q:
        return []
    want = "ton" if chain == "ton" else ("solana" if chain == "sol" else "")
    ql = q.lower()
    rows = []
    if want != "solana":
        rows = [x for x in _assets() if ql in (x["symbol"] + " " + x["name"]).lower()]
    if not rows and want != "ton":
        return _search_ds(q, limit, "solana")
    rows.sort(key=lambda x: (_rank(x, q), -x["liq"]))
    return rows[:limit]
''', "", "drop dup search")

p.write_text(s, encoding="utf-8")
print("written")
