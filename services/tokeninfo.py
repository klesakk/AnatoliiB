import threading
import requests, time
from urllib.parse import quote
from services import ton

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


def _raw(addr: str) -> str:
    """Raw workchain:hex form of an EQ/UQ address; "" when unparsable."""
    try:
        import base64
        a0 = (addr or "").strip()
        if ":" in a0:
            return a0.lower()
        b = base64.urlsafe_b64decode(a0 + "=" * (-len(a0) % 4))
        if len(b) < 34:
            return ""
        return "%d:%s" % (b[1], b[2:34].hex())
    except Exception:
        return ""


def _ds_pool(addr: str):
    try:
        r = requests.get(f"https://api.dexscreener.com/latest/dex/tokens/{addr}", timeout=4, headers=ton._hdr())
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
            r = requests.get(GT.format(net, addr), headers={"Accept": "application/json", **ton._hdr()}, timeout=4)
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


_PF: dict = {}


def _find_pool(addr: str) -> str:
    hit = _PF.get(addr)
    if hit and time.time() - hit[0] < 3600:
        return hit[1]
    out = ""
    try:
        hd = requests.get(f"{TONA}/v2/jettons/{addr}/holders",
                          params={"limit": 8, "offset": 0}, timeout=4, headers=ton._hdr())
        if hd.status_code == 200:
            for it in ((hd.json() or {}).get("addresses") or [])[:8]:
                a0 = ((it.get("owner") or {}).get("address")) or ""
                if not a0 or a0 == addr:
                    continue
                try:
                    ev = requests.get(f"{TONA}/v2/accounts/{a0}/events",
                                      params={"limit": 12}, timeout=4, headers=ton._hdr())
                    if ev.status_code != 200:
                        continue
                    for e in ((ev.json() or {}).get("events") or []):
                        for act in (e.get("actions") or []):
                            if act.get("JettonSwap"):
                                out = a0
                                break
                        if out:
                            break
                except Exception:
                    continue
                if out:
                    break
    except Exception:
        pass
    _PF[addr] = (time.time(), out)
    return out


def _fetch_ton(addr: str) -> dict:
    out = {"pair": None, "rug": {}, "holders": None, "top10": None,
           "lp_locked": None, "authorities": [], "verification": ""}
    meta = {}
    try:
        r = requests.get(f"{TONA}/v2/jettons/{addr}", timeout=4, headers=ton._hdr())
        if r.status_code == 200:
            meta = r.json() or {}
    except Exception:
        pass
    jm = meta.get("metadata") or {}
    out["holders"] = meta.get("holders_count")
    out["symbol"] = jm.get("symbol") or ""
    out["name"] = jm.get("name") or ""
    out["decimals"] = int(jm.get("decimals") or 9)
    if not jm.get("symbol"):
        try:
            _jr = requests.get("https://toncenter.com/api/v3/jetton/masters",
                               params={"address": addr, "limit": 1}, timeout=5)
            if _jr.status_code == 200:
                _m0 = ((_jr.json() or {}).get("jetton_masters") or [{}])[0]
                _jc = _m0.get("jetton_content") or {}
                if isinstance(_jc.get("data"), dict):
                    _jc = _jc["data"]
                jm = {"symbol": _jc.get("symbol") or "", "name": _jc.get("name") or "",
                      "decimals": _jc.get("decimals") or 9}
                out["symbol"] = jm["symbol"]
                out["name"] = jm["name"]
                out["decimals"] = int(jm["decimals"] or 9)
                if _m0.get("total_supply"):
                    meta["total_supply"] = _m0["total_supply"]
        except Exception:
            pass
    try:
        out["supply"] = int(meta.get("total_supply") or 0) / (10 ** int(jm.get("decimals") or 9))
    except Exception:
        out["supply"] = 0
    if (meta.get("admin") or {}).get("address"):
        out["authorities"].append("админ")
    out["verification"] = (meta.get("verification") or "").lower()

    def _top10():
        try:
            if int(meta.get("holders_count") or 0) <= 20:
                return None
            hd = requests.get(f"{TONA}/v2/jettons/{addr}/holders",
                              params={"limit": 10, "offset": 0}, timeout=4, headers=ton._hdr())
            if hd.status_code != 200:
                return None
            items = (hd.json() or {}).get("addresses") or []
            tot = float(meta.get("total_supply") or 0)
            top = sum(float(i.get("balance") or 0) for i in items[:10])
            if tot > 0 and top > 0:
                return min(100.0, top / tot * 100.0)
        except Exception:
            return None
        return None

    import concurrent.futures as _cf
    _tpool = _cf.ThreadPoolExecutor(max_workers=1)
    _tf = _tpool.submit(_top10)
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
            _r2 = requests.get(DS.format(addr), timeout=4, headers=ton._hdr())
            if _r2.status_code == 200:
                _ps = [x for x in ((_r2.json() or {}).get("pairs") or [])
                       if (x.get("chainId") or "") == "ton"]
                if _ps:
                    _p2 = max(_ps, key=lambda x: _f((x.get("liquidity") or {}).get("usd")))
                    out["pair"] = _p2
        except Exception:
            pass
    if not out.get("pair"):
        try:
            r = requests.get(f"{TONA}/v2/rates", params={"tokens": addr, "currencies": "usd"}, timeout=4, headers=ton._hdr())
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
    if not (out.get("pair") or {}).get("pairAddress"):
        _cv = ""
        try:
            import services.chart as _ch0
            _r0 = _raw(addr)
            if _r0 and _ch0._dex_trades(_r0):
                _cv = _r0
        except Exception:
            _cv = ""
        if not _cv:
            try:
                import services.ton_trading as _tt
                _cv = _tt.presale_of(addr)
            except Exception:
                _cv = ""
        if _cv:
            if not out.get("pair"):
                out["pair"] = {"chainId": "ton", "dexId": "curve",
                               "baseToken": {"address": addr,
                                             "name": jm.get("name") or "",
                                             "symbol": jm.get("symbol") or ""},
                               "info": {"imageUrl": jm.get("image"), "socials": []}}
            out["pair"]["pairAddress"] = _cv
            out["pair"]["dexId"] = "presale"
    if out.get("pair") and not out["pair"].get("pairAddress"):
        try:
            _pl = _find_pool(addr)
            if _pl:
                out["pair"]["pairAddress"] = _pl
                out["pair"]["dexId"] = "pool"
        except Exception:
            pass
    _pa0 = (out.get("pair") or {}).get("pairAddress") or ""
    if _pa0 and _raw(_pa0) == _raw(addr):
        out["pair"]["dexId"] = "presale"
    try:
        _pr = _f((out.get("pair") or {}).get("priceUsd"))
        _pdx = (out.get("pair") or {}).get("dexId")
        if _pdx == "presale" and (out.get("pair") or {}).get("pairAddress"):
            try:
                import services.chart as _ch9
                import services.ton_trading as _tt9
                _bd9 = _tt9.bonding_data(addr)
                _x9, _y9 = int(_bd9[1]), int(_bd9[3])
                if _x9 > 0 and _y9 > 0:
                    _pn9 = _x9 / _y9
                    out["pair"]["priceNative"] = repr(_pn9)
                    _u9 = float(_ch9._tonusd() or 0)
                    if _u9:
                        out["pair"]["priceUsd"] = repr(_pn9 * _u9)
                        _pr = _pn9 * _u9
            except Exception:
                pass
        _is_cv = _pdx == "curve"
        if (not _pr or _is_cv) and (out.get("pair") or {}).get("pairAddress"):
            import services.chart as _ch
            _tr = _ch._dex_trades(out["pair"]["pairAddress"])
            if not _tr:
                _alt, _altd = "", ""
                _r1 = _raw(addr)
                if _r1 and _ch._dex_trades(_r1):
                    _alt, _altd = _r1, "curve"
                if not _alt:
                    try:
                        _alt, _altd = _find_pool(addr) or "", "pool"
                    except Exception:
                        _alt = ""
                if not _alt:
                    try:
                        import services.ton_trading as _tt1
                        _alt, _altd = _tt1.presale_of(addr) or "", "curve"
                    except Exception:
                        _alt = ""
                if _alt and _alt != out["pair"]["pairAddress"]:
                    out["pair"]["pairAddress"] = _alt
                    out["pair"]["dexId"] = _altd
                    _tr = _ch._dex_trades(_alt)
            if _tr:
                _pn = float(_tr[-1][1])
                out["pair"]["priceNative"] = repr(_pn)
                _usd = float(_ch._tonusd() or 0)
                _pr = _pn * _usd
                if _pr:
                    out["pair"]["priceUsd"] = repr(_pr)
                _now = time.time()

                def _seg(sec):
                    _lo = _now - sec
                    return [t for t in _tr if t[0] >= _lo]

                def _pct(sec):
                    _s = _seg(sec)
                    if not _s:
                        return "0"
                    _p0 = float(_s[0][1])
                    return ("%.2f" % ((_pn - _p0) / _p0 * 100.0)) if _p0 > 0 else "0"

                out["pair"]["priceChange"] = {"m5": _pct(300), "h1": _pct(3600),
                                              "h6": _pct(21600), "h24": _pct(86400)}
                out["pair"]["volume"] = {"h24": "%.2f" % (sum(t[2] for t in _seg(86400)) * _usd)}
                out["pair"]["pairCreatedAt"] = int(_tr[0][0] * 1000)
                try:
                    _bl = 0.0
                    try:
                        _ar = requests.get(f"{TONA}/v2/accounts/{out['pair']['pairAddress']}",
                                           timeout=5, headers=ton._hdr())
                        if _ar.status_code == 200:
                            _bl = float((_ar.json() or {}).get("balance") or 0) / 1e9
                    except Exception:
                        _bl = 0.0
                    if not _bl:
                        for _u in ("https://toncenter.com/api/v2/getAddressBalance",
                                   "https://toncenter.com/api/v3/addressInformation"):
                            _br = requests.get(_u, params={"address": out["pair"]["pairAddress"]},
                                               timeout=5)
                            if _br.status_code == 200:
                                _bd = _br.json() or {}
                                _bl = _f(_bd.get("result") or _bd.get("balance")) / 1e9
                                if _bl:
                                    break
                    if _bl:
                        out["pair"]["liquidity"] = {"usd": "%.2f" % (_bl * 2 * _usd)}
                except Exception:
                    pass
        _dec = int(out.get("decimals") or 9)
        _sup = _f(meta.get("total_supply")) / (10 ** _dec)
        if _pr and _sup and out.get("pair") and not out["pair"].get("fdv"):
            out["pair"]["fdv"] = "%.2f" % (_pr * _sup)
            out["pair"]["marketCap"] = out["pair"]["fdv"]
    except Exception:
        pass
    try:
        _t10 = _tf.result(timeout=5)
        if _t10:
            out["top10"] = _t10
    except Exception:
        pass
    _tpool.shutdown(wait=False)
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
        r = requests.get(DS.format(mint), timeout=4, headers=ton._hdr())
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
        r = requests.get(RC.format(mint), timeout=4, headers=ton._hdr())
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
    liq = _f(((info.get("pair") or {}).get("liquidity") or {}).get("usd"))
    thin = bool(liq and liq < 5000)
    if (info.get("verification") or "") == "blacklist":
        dangers.append("токен в чёрном списке tonapi")
    for a in info.get("authorities") or []:
        if a == "админ":
            (dangers if thin else warns).append(f"право {a} активно")
        else:
            dangers.append(f"право {a} активно")
    score = _f(rug.get("score_normalised"))
    if liq and liq < 5000:
        warns.append(f"тонкая ликвидность ${compact(liq)}")
    if info.get("lp_locked") is not None and info["lp_locked"] < 80:
        warns.append(f"LP заблокирован {info['lp_locked']:.0f}%")
    hc = int(info.get("holders") or 0)
    if info.get("top10") is not None and info["top10"] > (60 if hc < 100 else 40):
        warns.append(f"топ-10 держат {info['top10']:.0f}%")
    warns = list(dict.fromkeys(warns))
    dangers = list(dict.fromkeys(dangers))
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
        r = requests.get(DS.format(SOL), timeout=4, headers=ton._hdr())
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
        r = requests.get(SRCH.format(q), timeout=4, headers=ton._hdr())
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
    return rows[:limit]


GT_SEARCH = "https://api.geckoterminal.com/api/v2/search/pools?query={}&network={}"
GTH = {"Accept": "application/json;version=20230302"}


_GS: dict = {}


def _gt(q: str, net: str) -> list:
    key = ((q or "").lower(), net)
    hit = _GS.get(key)
    if hit and time.time() - hit[0] < 15:
        return hit[1]
    data = []
    for i in range(2):
        try:
            r = requests.get(GT_SEARCH.format(quote(q), net), headers=GTH, timeout=2)
            if r.status_code == 429:
                time.sleep(0.25 * (i + 1))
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
        _GS[key] = (time.time(), data)
    return data


_SR: dict = {}


def _local_search(q: str, limit: int = 8) -> list:
    ql = (q or "").strip().lower()
    if len(ql) < 2:
        return []
    hits = []
    for a in _assets_bg():
        s = (a.get("symbol") or "").lower()
        n = (a.get("name") or "").lower()
        if s == ql:
            r = 0
        elif s.startswith(ql):
            r = 1
        elif ql in s:
            r = 2
        elif ql in n:
            r = 3
        else:
            continue
        hits.append((r, a))
    if not hits:
        return []
    hits.sort(key=lambda x: (x[0], -float(x[1].get("liq") or 0)))
    return [{"mint": a["mint"], "symbol": a.get("symbol") or "?", "name": a.get("name") or "",
             "chain": "ton", "liq": float(a.get("liq") or 0), "fdv": 0.0, "vol": 0.0,
             "price": "?", "chg24": 0.0, "icon": a.get("icon") or "", "pair": None}
            for _, a in hits[:limit]]


def _enrich(rows: list) -> list:
    """Fills liquidity/FDV/volume from dexscreener when rows are empty."""
    if not any((r.get("liq") or 0) <= 0 for r in rows):
        return rows
    from concurrent.futures import ThreadPoolExecutor

    def one(r):
        if (r.get("liq") or 0) > 0:
            return r
        try:
            at = (_ds_pool(r["mint"]) or {}).get("attributes") or {}
            r["liq"] = _f(at.get("reserve_in_usd")) or r.get("liq") or 0.0
            r["fdv"] = _f(at.get("fdv_usd")) or r.get("fdv") or 0.0
            r["vol"] = _f((at.get("volume_usd") or {}).get("h24")) or r.get("vol") or 0.0
            ch = _f((at.get("price_change_percentage") or {}).get("h24"))
            if ch:
                r["chg24"] = ch
            if not r.get("price") or r.get("price") == "?":
                r["price"] = at.get("base_token_price_usd") or r.get("price")
        except Exception:
            pass
        return r

    with ThreadPoolExecutor(8) as ex:
        return list(ex.map(one, rows))


def search(q: str, limit: int = 8, chain: str = "") -> list:
    k = ((q or "").strip().lower(), chain)
    h = _SR.get(k)
    if h and _t.time() - h[0] < 60:
        return h[1]
    local = _local_search(q, limit)
    if local:
        local = _enrich(local)
        if len(_SR) > 400:
            _SR.clear()
        _SR[k] = (_t.time(), local)
        return local
    rows = _search_uncached(q, limit, chain)
    if rows:
        rows = _enrich(rows)
        if len(_SR) > 400:
            _SR.clear()
        _SR[k] = (_t.time(), rows)
    return rows


def _search_uncached(q: str, limit: int = 8, chain: str = "") -> list:
    q = (q or "").strip()
    if not q:
        return []
    want = "ton" if chain == "ton" else ("solana" if chain == "sol" else "")
    nets = ["ton"]
    out = {}
    for net in nets:
        for it in _gt(q, net):
            at = it.get("attributes") or {}
            rel = it.get("relationships") or {}
            bid = ((rel.get("base_token") or {}).get("data") or {}).get("id") or ""
            if not bid:
                bid = it.get("id") or ""
            mint = bid.split("_", 1)[1] if "_" in bid else ""
            if not mint or mint in out:
                continue
            nm = at.get("name") or ""
            out[mint] = {
                "mint": mint,
                "symbol": (nm.split(" / ")[0].strip() or "?"),
                "name": nm.replace(" / ", " · "),
                "chain": net,
                "liq": _f(at.get("reserve_in_usd")),
                "fdv": _f(at.get("fdv_usd")),
                "vol": _f((at.get("volume_usd") or {}).get("h24")),
                "price": at.get("base_token_price_usd") or "?",
                "chg24": _f((at.get("price_change_percentage") or {}).get("h24")),
                "icon": "",
                "pair": it,
            }
    if not out:
        return _search_ds(q, limit, want)
    ql = q.lower()
    rows = [x for x in out.values()
            if ql in (x["symbol"] + " " + x["name"]).lower()]
    if not rows:
        rows = list(out.values())
    rows.sort(key=lambda x: (_rank(x, q), -x["liq"]))
    try:
        _im = {a.get("mint"): a.get("icon") or "" for a in _assets_bg()}
        for x in rows:
            if not x.get("icon"):
                x["icon"] = _im.get(x["mint"]) or ""
    except Exception:
        pass
    return rows[:limit]

def _snap_ton(addr: str) -> dict:
    try:
        r = requests.get(GT.format("ton", addr), headers={"Accept": "application/json"},
                         timeout=4)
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
                         params={"tokens": addr, "currencies": "usd"}, timeout=4,
                         headers=ton._hdr())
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
        r = requests.get(DS.format(mint), timeout=4, headers=ton._hdr())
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
        r = requests.get(DS.format(mint), timeout=4, headers=ton._hdr())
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
        r = requests.get(GT_TREND, params={"page": 1}, timeout=4,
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
            items = [x for x in (requests.get(BOOST, timeout=4, headers=ton._hdr()).json() or [])
                     if x.get("chainId") == "ton"]
            for it in items[:limit]:
                addr = it.get("tokenAddress")
                if not addr:
                    continue
                try:
                    pairs = (requests.get(DS.format(addr), timeout=4, headers=ton._hdr()).json() or {}).get("pairs") or []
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
_A_BUSY = {"on": False}


def _assets_safe() -> None:
    try:
        _assets_refresh()
    finally:
        _A_BUSY["on"] = False


def _assets_bg() -> list:
    """Текущие строки сразу, обновление — в фоне."""
    rows = _A["rows"]
    if (not rows or _t.time() - _A["at"] >= _A_TTL) and not _A_BUSY["on"]:
        _A_BUSY["on"] = True
        threading.Thread(target=_assets_safe, daemon=True).start()
    return rows


def warm() -> None:
    _assets_bg()


def _assets() -> list:
    return _assets_refresh()


def _assets_refresh() -> list:
    now = _t.time()
    if _A["rows"] and now - _A["at"] < _A_TTL:
        return _A["rows"]
    try:
        r = requests.get("https://api.ston.fi/v1/assets", timeout=12)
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
    rows = sorted(_assets_bg() or _assets(), key=lambda x: -x["liq"])[:limit]
    return [{"symbol": r["symbol"], "mint": r["mint"], "liq": r["liq"], "chg": r["chg24"]}
            for r in rows]
