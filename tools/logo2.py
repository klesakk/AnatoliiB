import io
p = "services/chart.py"
s = io.open(p, encoding="utf-8").read()
if "_lu = str(meta.get(\"img\")" not in s:
    b = '    img.save(path, "JPEG", quality=84)\n'
    assert s.count(b) >= 1, ("b", s.count(b))
    c = '''    _lu = str(meta.get("img") or "")
    if _lu:
        try:
            _li = _net_img(_lu)
            if _li is not None:
                _ls = 62
                _lc = _cover(_li.convert("RGB"), _ls, _ls)
                _lm = Image.new("L", (_ls, _ls), 0)
                ImageDraw.Draw(_lm).rounded_rectangle([0, 0, _ls, _ls], 14, fill=255)
                _lx, _ly = w - _ls - 26, h - _ls - 24
                img.paste(_lc, (_lx, _ly), _lm)
                ImageDraw.Draw(img).rounded_rectangle(
                    [_lx, _ly, _lx + _ls, _ly + _ls], 14, outline=(44, 54, 68), width=2)
        except Exception:
            pass
'''
    s = s.replace(b, c + b, 1)
    io.open(p, "w", encoding="utf-8").write(s)

p2 = "services/tokeninfo.py"
s2 = io.open(p2, encoding="utf-8").read()
if "def _enrich(" not in s2:
    a = "def search(q: str, limit: int = 8, chain: str = \"\") -> list:\n"
    assert s2.count(a) == 1, ("a", s2.count(a))
    blk = '''def _enrich(rows: list) -> list:
    """Добивает ликвидность/FDV/объём по dexscreener, если строки пустые."""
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


'''
    s2 = s2.replace(a, blk + a, 1)
    c = '''    local = _local_search(q, limit)
    if local:
'''
    assert s2.count(c) == 1, ("c", s2.count(c))
    s2 = s2.replace(c, '''    local = _local_search(q, limit)
    if local:
        local = _enrich(local)
''', 1)
    d = '''    rows = _search_uncached(q, limit, chain)
    if rows:
'''
    assert s2.count(d) == 1, ("d", s2.count(d))
    s2 = s2.replace(d, '''    rows = _search_uncached(q, limit, chain)
    if rows:
        rows = _enrich(rows)
''', 1)
    io.open(p2, "w", encoding="utf-8").write(s2)
print("ok")
