import requests, time
from urllib.parse import quote

DS = "https://api.dexscreener.com/latest/dex/tokens/{}"
RC = "https://api.rugcheck.xyz/v1/tokens/{}/report"

def _f(v, default=0.0):
    try:
        return float(v)
    except (TypeError, ValueError):
        return default

GT = "https://api.geckoterminal.com/api/v2/networks/{}/tokens/{}/pools"
TONA = "https://tonapi.io"


def is_ton(a: str) -> bool:
    a = (a or "").strip()
    if ":" in a:
        return True
    return 44 <= len(a) <= 49 and a[:2] in ("EQ", "UQ", "kQ", "0Q")


def _ms(iso):
    try:
        return int(iso)
    except Exception:
        pass
    try:
        from datetime import datetime
        return int(datetime.fromisoformat(str(iso).replace("Z", "+00:00")).timestamp() * 1000)
    except Exception:
        return None


def _ds_pool(addr: str):
    try:
        r = requests.get(f"https://api.dexscreener.com/latest/dex/tokens/{addr}", timeout=6)
        if r.status_code != 200:
            return None
        ps = (r.json() or {}).get("pairs") or []
        if not ps:
            return None
        p = max(ps, key=lambda x: _f((x.get("liquidity") or {}).get("usd")))
        return {"attributes": {
            "address": p.get("pairAddress"),
            "base_token_price_usd": p.get("priceUsd"),
            "base_token_price_native_currency": p.get("priceNative"),
            "fdv_usd": p.get("fdv"),
            "market_cap_usd": p.get("marketCap"),
            "reserve_in_usd": (p.get("liquidity") or {}).get("usd"),
            "volume_usd": p.get("volume") or {},
            "price_change_percentage": p.get("priceChange") or {},
            "transactions": p.get("txns") or {},
            "pool_created_at": p.get("pairCreatedAt"),
            "info": {"imageUrl": (p.get("info") or {}).get("imageUrl"),
                     "socials": (p.get("info") or {}).get("socials") or []},
        }}
    except Exception:
        return None


def _gt_pool(net: str, addr: str):
    if net == "ton":
        p = _ds_pool(addr)
        if p:
            return p
    r = None
    for i in range(2):
        try:
            r = requests.get(GT.format(net, addr), headers={"Accept": "application/json"}, timeout=6)
        except Exception:
            return None
        if r.status_code == 429:
            time.sleep(0.8 * (i + 1))
            continue
        break
    if r is None or r.status_code != 200:
        return _ds_pool(addr) if net == "ton" else None
    d = (r.json() or {}).get("data") or []
    if not d:
        return _ds_pool(addr) if net == "ton" else None
    return max(d, key=lambda p: _f((p.get("attributes") or {}).get("reserve_in_usd")))


def _fetch_ton(addr: str) -> dict:
    out = {"pair": None, "rug": {}, "holders": None, "top10": None,
           "lp_locked": None, "authorities": []}
    meta = {}
    try:
        r = requests.get(f"{TONA}/v2/jettons/{addr}", timeout=6)
        if r.status_code == 200:
            meta = r.json() or {}
    except Exception:
        pass
    jm = meta.get("metadata") or {}
    out["holders"] = meta.get("holders_count")
    out["symbol"] = jm.get("symbol") or ""
    out["name"] = jm.get("name") or ""
    out["decimals"] = int(jm.get("decimals") or 9)
    try:
        out["supply"] = int(meta.get("total_supply") or 0) / (10 ** int(jm.get("decimals") or 9))
    except Exception:
        out["supply"] = 0
    if (meta.get("admin") or {}).get("address"):
        out["authorities"].append("админ")
    try:
        p = _gt_pool("ton", addr)
        if p:
            at = p.get("attributes") or {}
            out["pair"] = {
                "chainId": "ton",
                "dexId": "stonfi",
                "url": f"https://www.geckoterminal.com/ton/pools/{at.get('address')}",
                "pairAddress": at.get("address"),
                "baseToken": {"address": addr, "name": jm.get("name") or "", "symbol": jm.get("symbol") or ""},
                "priceUsd": at.get("base_token_price_usd"),
                "priceNative": at.get("base_token_price_native_currency"),
                "fdv": at.get("fdv_usd"),
                "marketCap": at.get("market_cap_usd"),
                "liquidity": {"usd": at.get("reserve_in_usd")},
                "volume": at.get("volume_usd") or {},
                "priceChange": at.get("price_change_percentage") or {},
                "txns": at.get("transactions") or {},
                "pairCreatedAt": _ms(at.get("pool_created_at")),
                "info": {"imageUrl": jm.get("image"), "socials": []},
            }
    except Exception:
        pass
    if not out.get("pair"):
        try:
            r = requests.get(f"{TONA}/v2/rates", params={"tokens": addr, "currencies": "usd"}, timeout=6)
            rt = ((r.json() or {}).get("rates") or {}).get(addr) or {}
            usd = (rt.get("prices") or {}).get("USD")
            if usd:
                ch = rt.get("diff_24h") or {}
                out["pair"] = {
                    "chainId": "ton", "dexId": "stonfi",
                    "baseToken": {"address": addr, "name": jm.get("name") or "",
                                  "symbol": jm.get("symbol") or ""},
                    "priceUsd": usd,
                    "priceChange": {"h24": str(ch.get("USD") or "0").replace("+", "").replace("\u2212", "-")},
                    "info": {"imageUrl": jm.get("image"), "socials": []},
                }
        except Exception:
            pass
    return out


TON_MAJORS = {
    "EQAvlWFDxGF2lXm67y4yzC17wYKD9A0guwPkMs1gOsM__NOT",
    "EQCxE6mUtQJKFnGfaROTKOt1lZbDiiX1kCixRv7Nw2Id_sDs",
}


def _ton_score(pair: dict) -> int:
    liq = _f((pair.get("liquidity") or {}).get("usd"))
    vol = _f((pair.get("volume") or {}).get("h24"))
    t = (pair.get("txns") or {}).get("h24") or {}
    txns = _f(t.get("buys")) + _f(t.get("sells"))
    fdv = _f(pair.get("fdv")) or _f(pair.get("marketCap"))
    age = (time.time() * 1000 - _f(pair.get("pairCreatedAt"))) / 86400000
    s = 40.0
    if liq >= 250_000:
        s += 25
    elif liq >= 100_000:
        s += 18
    elif liq >= 50_000:
        s += 12
    elif liq >= 20_000:
        s += 6
    else:
        s -= 20
    if vol >= 100_000:
        s += 12
    elif vol >= 30_000:
        s += 6
    if age >= 30:
        s += 10
    elif age >= 7:
        s += 5
    if txns >= 500:
        s += 8
    elif txns >= 100:
        s += 4
    if fdv and liq and fdv / liq > 400:
        s -= 10
    if (pair.get("baseToken") or {}).get("address") in TON_MAJORS:
        s = max(s, 85)
    return int(max(0, min(95, s)))


def _fetch(mint: str) -> dict:
    if is_ton(mint):
        return _fetch_ton(mint)
    out = {"pair": None, "rug": {}, "holders": None, "top10": None,
           "lp_locked": None, "authorities": []}
    try:
        r = requests.get(DS.format(mint), timeout=6)
        if r.status_code == 200:
            pairs = (r.json() or {}).get("pairs") or []
            if pairs:
                out["pair"] = max(pairs, key=lambda p: _f((p.get("liquidity") or {}).get("usd")))
    except Exception:
        pass
    pr = out["pair"] or {}
    if (pr.get("chainId") or "") == "ton":
        out["rug"] = {"score_normalised": _ton_score(pr)}
        return out
    try:
        r = requests.get(RC.format(mint), timeout=6)
        if r.status_code == 200:
            d = r.json() or {}
            out["rug"] = d
            out["holders"] = d.get("totalHolders")
            tops = d.get("topHolders") or []
            if tops:
                out["top10"] = sum(_f(h.get("pct")) for h in tops[:10])
            mk = d.get("markets") or []
            if mk:
                lp = (mk[0].get("lp") or {}).get("lpLockedPct")
                if lp is not None:
                    out["lp_locked"] = _f(lp)
            tok = d.get("token") or {}
            if tok.get("mintAuthority"):
                out["authorities"].append("минт")
            if tok.get("freezeAuthority"):
                out["authorities"].append("заморозка")
    except Exception:
        pass
    return out

def compact(v) -> str:
    v = _f(v)
    for lim, suf in ((1e9, "B"), (1e6, "M"), (1e3, "K")):
        if abs(v) >= lim:
            return f"{v / lim:.1f}{suf}"
    return f"{v:.0f}"

def price(v) -> str:
    v = _f(v)
    if v >= 1:
        return f"{v:.4f}"
    if v >= 0.001:
        return f"{v:.6f}"
    if v >= 0.00000001:
        return f"{v:.9f}".rstrip("0")
    return f"{v:.12f}".rstrip("0")

def age(ms) -> str:
    if not ms:
        return "?"
    import time
    s = max(0, time.time() - _f(ms) / 1000)
    if s < 3600:
        return f"{int(s // 60)}м"
    if s < 86400:
        return f"{int(s // 3600)}ч"
    return f"{int(s // 86400)}д"

def chg(pair, key) -> str:
    v = _f((pair or {}).get("priceChange", {}).get(key))
    return f"{v:+.0f}%"

def chart_url(mint: str, pair) -> str:
    if pair and pair.get("url"):
        return pair["url"]
    if is_ton(mint):
        return f"https://tonviewer.com/{mint}"
    return f"https://dexscreener.com/solana/{mint}"

def verdict(info: dict) -> tuple[str, list[str]]:
    """Возвращает (значок-ключ, строки-предупреждения)."""
    warns = []
    dangers = []
    rug = info.get("rug") or {}
    for d in (rug.get("risks") or []):
        lvl = (d.get("level") or "").lower()
        if lvl == "danger":
            dangers.append(d.get("name") or "риск")
        elif lvl == "warn":
            warns.append(d.get("name") or "риск")
    for a in info.get("authorities") or []:
        (warns if a == "админ" else dangers).append(f"право {a} активно")
    score = _f(rug.get("score_normalised"))
    liq = _f(((info.get("pair") or {}).get("liquidity") or {}).get("usd"))
    if liq and liq < 5000:
        warns.append(f"тонкая ликвидность ${compact(liq)}")
    if info.get("lp_locked") is not None and info["lp_locked"] < 80:
        warns.append(f"LP заблокирован {info['lp_locked']:.0f}%")
    if info.get("top10") is not None and info["top10"] > 40:
        warns.append(f"топ-10 держат {info['top10']:.0f}%")
    if dangers:
        return "bad", dangers + warns
    if warns or score >= 60:
        return "warn", warns or [f"оценка безопасности {score:.0f}"]
    return "good", []

import time as _t
SOL = "So11111111111111111111111111111111111111112"
_cache = {"at": 0.0, "data": {"price": 0.0, "tx": 0, "vol": 0.0}}

def sol_market() -> dict:
    if _t.time() - _cache["at"] < 60:
        return _cache["data"]
    price, tx, vol = 0.0, 0, 0.0
    try:
        r = requests.get(DS.format(SOL), timeout=8)
        pairs = (r.json() or {}).get("pairs") or []
        for p in pairs[:8]:
            if not price:
                price = _f(p.get("priceUsd"))
            t = (p.get("txns") or {}).get("h24") or {}
            tx += int(_f(t.get("buys"))) + int(_f(t.get("sells")))
            vol += _f((p.get("volume") or {}).get("h24"))
    except Exception:
        pass
    data = {"price": price, "tx": tx, "vol": vol}
    _cache.update(at=_t.time(), data=data)
    return data
SRCH = "https://api.dexscreener.com/latest/dex/search?q={}"

def _rank(r: dict, q: str) -> int:
    ql = q.lower()
    sym = (r.get("symbol") or "").lower()
    nm = (r.get("name") or "").lower()
    if sym == ql or nm == ql:
        return 0
    if sym.startswith(ql):
        return 1
    if nm.startswith(ql):
        return 2
    if ql in sym:
        return 3
    if ql in nm:
        return 4
    return 5


def _search_ds(q: str, limit: int = 8, chain: str = "") -> list:
    out = {}
    q = (q or "").strip()
    if len(q) < 2:
        return []
    want = "ton" if chain == "ton" else ("solana" if chain == "sol" else "")
    try:
        r = requests.get(SRCH.format(q), timeout=6)
        if r.status_code != 200:
            return []
        pairs = (r.json() or {}).get("pairs") or []
    except Exception:
        return []
    for p in pairs:
        cid = p.get("chainId") or ""
        if want and cid != want:
            continue
        base = p.get("baseToken") or {}
        mint = base.get("address")
        if not mint or mint in out:
            continue
        out[mint] = {
            "mint": mint,
            "symbol": base.get("symbol") or "?",
            "name": base.get("name") or "",
            "chain": cid,
            "liq": _f((p.get("liquidity") or {}).get("usd")),
            "fdv": _f(p.get("fdv")),
            "vol": _f((p.get("volume") or {}).get("h24")),
            "price": p.get("priceUsd") or "?",
            "chg24": _f((p.get("priceChange") or {}).get("h24")),
            "icon": ((p.get("info") or {}).get("imageUrl")) or "",
            "pair": p,
        }
    rows = list(out.values())
    rows.sort(key=lambda x: (_rank(x, q), -x["liq"]))
    try:
        from concurrent.futures import ThreadPoolExecutor
        with ThreadPoolExecutor(6) as ex:
            _ics = list(ex.map(lambda x: _icon(x["mint"]), rows))
        for x, _ic in zip(rows, _ics):
            x["icon"] = _ic
    except Exception:
        pass
    return rows[:limit]


GT_SEARCH = "https://api.geckoterminal.com/api/v2/search/pools?query={}&network={}"
GTH = {"Accept": "application/json"}


_GS: dict = {}


def _gt(q: str, net: str) -> list:
    key = ((q or "").lower(), net)
    hit = _GS.get(key)
    if hit and _t.time() - hit[0] < 20:
        return hit[1]
    data = []
    for i in range(2):
        try:
            r = requests.get(GT_SEARCH.format(quote(q), net), headers=GTH, timeout=3)
            if r.status_code == 429:
                time.sleep(0.35 * (i + 1))
                continue
            if r.status_code != 200:
                break
            data = (r.json() or {}).get("data") or []
            break
        except Exception:
            break
    if data:
        if len(_GS) > 300:
            _GS.clear()
        _GS[key] = (_t.time(), data)
    return data


_SR: dict = {}


def search(q: str, limit: int = 8, chain: str = "") -> list:
    key = ((q or "").strip().lower(), chain, limit)
    hit = _SR.get(key)
    if hit and _t.time() - hit[0] < 15:
        return hit[1]
    r = _search(q, limit, chain)
    if len(_SR) > 300:
        _SR.clear()
    _SR[key] = (_t.time(), r)
    return r


def _search(q: str, limit: int = 8, chain: str = "") -> list:
    q = (q or "").strip()
    if not q:
        return []
    want = "ton" if chain == "ton" else ("solana" if chain == "sol" else "")
    nets = [want] if want else ["ton", "solana"]
    out = {}
    for net in nets:
        for it in _gt(q, net):
            at = it.get("attributes") or {}
            rel = it.get("relationships") or {}
            bid = ((rel.get("base_token") or {}).get("data") or {}).get("id") or ""
            mint = bid.split("_", 1)[1] if "_" in bid else ""
            if not mint or mint in out:
                continue
            nm = at.get("name") or ""
            _sym = nm.split(" / ")[0].strip() or "?"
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
                "name": nm.replace(" / ", " · "),
                "chain": net,
                "liq": _f(at.get("reserve_in_usd")),
                "fdv": _f(at.get("fdv_usd")),
                "vol": _f((at.get("volume_usd") or {}).get("h24")),
                "price": at.get("base_token_price_usd") or "?",
                "chg24": _f((at.get("price_change_percentage") or {}).get("h24")),
                "chg1": _f((at.get("price_change_percentage") or {}).get("h1")),
                "chg6": _f((at.get("price_change_percentage") or {}).get("h6")),
                "icon": "",
                "pair": _pr,
            }
    if not out:
        if want != "solana":
            ql0 = q.lower()
            alt = [x for x in _assets() if ql0 in (x["symbol"] + " " + x["name"]).lower()]
            if alt:
                for x in alt:
                    d = _dsm(x["mint"])
                    if d["liq"]:
                        x["liq"], x["fdv"], x["vol"] = d["liq"], d["fdv"], d["vol"]
                        x["price"], x["chg24"] = d["price"], d["chg24"]
                    if not x.get("icon"):
                        x["icon"] = d["icon"]
                alt.sort(key=lambda x: (_rank(x, q), -x["liq"]))
                return alt[:limit]
        return _search_ds(q, limit, want)
    ql = q.lower()
    rows = [x for x in out.values()
            if ql in (x["symbol"] + " " + x["name"]).lower()]
    if not rows:
        rows = list(out.values())
    rows.sort(key=lambda x: (_rank(x, q), -x["liq"]))
    try:
        from concurrent.futures import ThreadPoolExecutor
        with ThreadPoolExecutor(6) as ex:
            _ics = list(ex.map(lambda x: _icon(x["mint"]), rows))
        for x, _ic in zip(rows, _ics):
            x["icon"] = _ic
    except Exception:
        pass
    return rows[:limit]

def _snap_ton(addr: str) -> dict:
    try:
        r = requests.get(GT.format("ton", addr), headers={"Accept": "application/json"},
                         timeout=6)
        if r.status_code == 200:
            d = (r.json() or {}).get("data") or []
            if d:
                at = (max(d, key=lambda p: _f((p.get("attributes") or {})
                                              .get("reserve_in_usd")))
                      .get("attributes") or {})
                return {"price": _f(at.get("base_token_price_usd")),
                        "liq": _f(at.get("reserve_in_usd")),
                        "fdv": _f(at.get("fdv_usd"))}
    except Exception:
        pass
    try:
        r = requests.get(f"{TONA}/v2/rates",
                         params={"tokens": addr, "currencies": "usd"}, timeout=5)
        rt = ((r.json() or {}).get("rates") or {}).get(addr) or {}
        usd = (rt.get("prices") or {}).get("USD")
        if usd:
            return {"price": _f(usd), "liq": 0.0, "fdv": 0.0}
    except Exception:
        pass
    return {}


def _snapshot_raw(mint: str) -> dict:
    try:
        if is_ton(mint):
            return _snap_ton(mint)
        r = requests.get(DS.format(mint), timeout=6)
        if r.status_code != 200:
            return {}
        pairs = (r.json() or {}).get("pairs") or []
        if not pairs:
            return {}
        p = max(pairs, key=lambda x: _f((x.get("liquidity") or {}).get("usd")))
        return {"price": _f(p.get("priceUsd")),
                "liq": _f((p.get("liquidity") or {}).get("usd")),
                "fdv": _f(p.get("fdv"))}
    except Exception:
        return {}


_SNAP: dict = {}


def snapshot(mint: str) -> dict:
    hit = _SNAP.get(mint)
    if hit and _t.time() - hit[0] < 12:
        return hit[1]
    d = _snapshot_raw(mint)
    if len(_SNAP) > 1500:
        _SNAP.clear()
    _SNAP[mint] = (_t.time(), d)
    return d

_EXTRA_C = {}


def extra(mint: str) -> dict:
    import time as _t
    hit = _EXTRA_C.get(mint)
    if hit and _t.time() - hit[0] < 60:
        return hit[1]
    try:
        r = requests.get(DS.format(mint), timeout=8)
        if r.status_code != 200:
            return {}
        pairs = (r.json() or {}).get("pairs") or []
        if not pairs:
            return {}
        p = max(pairs, key=lambda x: _f((x.get("liquidity") or {}).get("usd")))
        ch = p.get("priceChange") or {}
        out = {"pair": p.get("pairAddress") or "", "price": _f(p.get("priceUsd")),
                "mcap": _f(p.get("marketCap") or p.get("fdv")),
                "liq": _f((p.get("liquidity") or {}).get("usd")),
                "vol24": _f((p.get("volume") or {}).get("h24")),
                "ch1h": _f(ch.get("h1")), "ch5m": _f(ch.get("m5"))}
        _EXTRA_C[mint] = (_t.time(), out)
        return out
    except Exception:
        return {}


BOOST = "https://api.dexscreener.com/token-boosts/top/v1"
_trend = {"at": 0.0, "data": []}


GT_TREND = "https://api.geckoterminal.com/api/v2/networks/ton/trending_pools"


def ton_trending(limit: int = 8) -> list:
    if _t.time() - _trend["at"] < 120 and _trend["data"]:
        return _trend["data"]
    out = []
    try:
        r = requests.get(GT_TREND, params={"page": 1}, timeout=6,
                         headers={"Accept": "application/json"})
        if r.status_code == 200:
            for p in ((r.json() or {}).get("data") or [])[:limit]:
                at = p.get("attributes") or {}
                base = (((p.get("relationships") or {}).get("base_token") or {})
                        .get("data") or {})
                addr = base.get("id") or ""
                if addr.startswith("ton_"):
                    addr = addr[4:]
                if not addr or any(x["mint"] == addr for x in out):
                    continue
                sym = (at.get("name") or "?").split("/")[0].strip()
                out.append({"mint": addr, "symbol": sym or "?",
                            "liq": _f(at.get("reserve_in_usd")),
                            "chg": _f((at.get("price_change_percentage") or {}).get("h24"))})
    except Exception:
        pass
    if not out:
        try:
            items = [x for x in (requests.get(BOOST, timeout=8).json() or [])
                     if x.get("chainId") == "ton"]
            for it in items[:limit]:
                addr = it.get("tokenAddress")
                if not addr:
                    continue
                try:
                    pairs = (requests.get(DS.format(addr), timeout=8).json() or {}).get("pairs") or []
                    if not pairs:
                        continue
                    p = pairs[0]
                    b = p.get("baseToken") or {}
                    out.append({"mint": addr, "symbol": b.get("symbol") or "?",
                                "liq": _f((p.get("liquidity") or {}).get("usd")),
                                "chg": _f((p.get("priceChange") or {}).get("h24"))})
                except Exception:
                    continue
        except Exception:
            pass
    _trend.update(at=_t.time(), data=out)
    return out


def trending(limit: int = 5) -> list:
    if _t.time() - _trend["at"] < 120 and _trend["data"]:
        return _trend["data"]
    out = []
    try:
        items = [x for x in (requests.get(BOOST, timeout=8).json() or [])
                 if x.get("chainId") == "solana"]
        for it in items[:limit]:
            addr = it.get("tokenAddress")
            if not addr:
                continue
            try:
                pairs = (requests.get(DS.format(addr), timeout=8).json() or {}).get("pairs") or []
                if not pairs:
                    continue
                p = pairs[0]
                b = p.get("baseToken") or {}
                out.append({"mint": addr, "symbol": b.get("symbol") or "?",
                            "liq": _f((p.get("liquidity") or {}).get("usd")),
                            "chg": _f((p.get("priceChange") or {}).get("h24"))})
            except Exception:
                continue
    except Exception:
        pass
    _trend.update(at=_t.time(), data=out)
    return out


_A = {"at": 0.0, "rows": []}
_A_TTL = 900


def _assets() -> list:
    now = _t.time()
    if _A["rows"] and now - _A["at"] < _A_TTL:
        return _A["rows"]
    try:
        r = requests.get("https://api.ston.fi/v1/assets", timeout=45)
        arr = (r.json() or {}).get("asset_list") or []
    except Exception:
        return _A["rows"]
    rows = []
    for a in arr:
        if a.get("blacklisted") or a.get("deprecated"):
            continue
        mm = a.get("contract_address") or ""
        if not mm:
            continue
        rows.append({
            "mint": mm,
            "symbol": a.get("symbol") or a.get("default_symbol") or "?",
            "name": a.get("display_name") or "",
            "icon": a.get("image_url") or "",
            "liq": float(a.get("priority") or 0),
            "chain": "ton",
            "fdv": "", "vol": "", "price": "?", "chg24": 0.0, "pair": None,
        })
    if rows:
        _A.update(at=now, rows=rows)
    return rows


_F: dict = {}
_IC: dict = {}


_DM: dict = {}


def _dsm(mint: str) -> dict:
    hit = _DM.get(mint)
    if hit and _t.time() - hit[0] < 30:
        return hit[1]
    d = {"liq": 0.0, "fdv": 0.0, "vol": 0.0, "price": "?", "chg24": 0.0, "icon": ""}
    try:
        r = requests.get("https://api.dexscreener.com/latest/dex/tokens/" + mint, timeout=2.5)
        if r.status_code == 200:
            best = None
            for p in ((r.json() or {}).get("pairs") or []):
                if (p.get("chainId") or "") not in ("ton", "solana"):
                    continue
                lq = _f((p.get("liquidity") or {}).get("usd"))
                if best is None or lq > _f((best.get("liquidity") or {}).get("usd")):
                    best = p
            if best:
                d["liq"] = _f((best.get("liquidity") or {}).get("usd"))
                d["fdv"] = _f(best.get("fdv") or best.get("marketCap"))
                d["vol"] = _f((best.get("volume") or {}).get("h24"))
                d["price"] = best.get("priceUsd") or "?"
                d["chg24"] = _f((best.get("priceChange") or {}).get("h24"))
                d["icon"] = (best.get("info") or {}).get("imageUrl") or ""
    except Exception:
        pass
    if len(_DM) > 800:
        _DM.clear()
    _DM[mint] = (_t.time(), d)
    return d


def _icon(mint: str) -> str:
    if mint in _IC:
        return _IC[mint]
    url = ""
    try:
        for a in _assets():
            if a.get("mint") == mint:
                url = a.get("image_url") or ""
                break
    except Exception:
        url = ""
    if not url:
        url = _dsm(mint).get("icon") or ""
    if len(_IC) > 800:
        _IC.clear()
    _IC[mint] = url
    return url


def fetch(mint: str) -> dict:
    hit = _F.get(mint)
    if hit and _t.time() - hit[0] < 15:
        return hit[1]
    d = _fetch(mint)
    if len(_F) > 800:
        _F.clear()
    _F[mint] = (_t.time(), d)
    return d


def trending(limit: int = 5) -> list:
    rows = sorted(_assets(), key=lambda x: -x["liq"])[:limit]
    return [{"symbol": r["symbol"], "mint": r["mint"], "liq": r["liq"], "chg": r["chg24"]}
            for r in rows]


def trending(limit: int = 5) -> list:
    rows = sorted(_assets(), key=lambda x: -x["liq"])[:limit]
    return [{"symbol": r["symbol"], "mint": r["mint"], "liq": r["liq"], "chg": r["chg24"]}
            for r in rows]
