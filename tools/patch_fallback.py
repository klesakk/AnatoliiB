from pathlib import Path

p = Path("services/tokeninfo.py")
s = p.read_text(encoding="utf-8")
old = '''def _icon(mint: str) -> str:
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
        try:
            r = requests.get("https://api.dexscreener.com/latest/dex/tokens/" + mint, timeout=4)
            if r.status_code == 200:
                for pr in ((r.json() or {}).get("pairs") or []):
                    u = (pr.get("info") or {}).get("imageUrl") or ""
                    if u:
                        url = u
                        break
        except Exception:
            url = ""
    if len(_IC) > 800:
        _IC.clear()
    _IC[mint] = url
    return url'''
new = '''_DM: dict = {}


def _dsm(mint: str) -> dict:
    hit = _DM.get(mint)
    if hit and _t.time() - hit[0] < 30:
        return hit[1]
    d = {"liq": 0.0, "fdv": 0.0, "vol": 0.0, "price": "?", "chg24": 0.0, "icon": ""}
    try:
        r = requests.get("https://api.dexscreener.com/latest/dex/tokens/" + mint, timeout=4)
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
    return url'''
assert s.count(old) == 1, s.count(old)
s = s.replace(old, new, 1)
a2 = '''            alt = [x for x in _assets() if ql0 in (x["symbol"] + " " + x["name"]).lower()]
            if alt:
                alt.sort(key=lambda x: (_rank(x, q), -x["liq"]))
                return alt[:limit]'''
b2 = '''            alt = [x for x in _assets() if ql0 in (x["symbol"] + " " + x["name"]).lower()]
            if alt:
                for x in alt:
                    d = _dsm(x["mint"])
                    if d["liq"]:
                        x["liq"], x["fdv"], x["vol"] = d["liq"], d["fdv"], d["vol"]
                        x["price"], x["chg24"] = d["price"], d["chg24"]
                    if not x.get("icon"):
                        x["icon"] = d["icon"]
                alt.sort(key=lambda x: (_rank(x, q), -x["liq"]))
                return alt[:limit]'''
assert s.count(a2) == 1, s.count(a2)
p.write_text(s.replace(a2, b2), encoding="utf-8")

p2 = Path("tg.py")
t = p2.read_text(encoding="utf-8")
o3 = '''            thumb_url=r["icon"] or None,
            input_message_content=InputTextMessageContent(message_text=body, parse_mode="HTML")))'''
n3 = '''            thumb_url=r["icon"] or None,
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[[
                Btn("\u041e\u0442\u043a\u0440\u044b\u0442\u044c \u043a\u0430\u0440\u0442\u043e\u0447\u043a\u0443", f"res:{r['mint']}",
                    "coin", "primary")]]),
            input_message_content=InputTextMessageContent(
                message_text=body, parse_mode="HTML",
                link_preview_options=LinkPreviewOptions(
                    url=TI.chart_url(r["mint"], r["pair"]),
                    prefer_small_media=True, show_above_text=True))))'''
assert t.count(o3) == 1, t.count(o3)
p2.write_text(t.replace(o3, n3), encoding="utf-8")
print("written")
