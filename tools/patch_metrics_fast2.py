import pathlib

P = pathlib.Path("tg.py")
s = P.read_text(encoding="utf-8")

old = "_EXC: dict = {}"
assert s.count(old) == 1, "exc"
s = s.replace(old, "_EXC: dict = {}\n_CURVE: dict = {}")

old = '''    meta, usd, ex = await asyncio.gather(_meta(), _usd(), _ex())
    px = float(ex.get("price") or 0)
    try:
        _pt0 = float(await asyncio.to_thread(Pos.current_price_ton, pos))
    except Exception:
        _pt0 = 0.0
    try:
        _tax, _liq_ton = await asyncio.to_thread(Pos.curve_info, mint)
    except Exception:
        _tax, _liq_ton = 0, 0.0
    if px <= 0:
        try:
            _pt = float(await asyncio.to_thread(Pos.current_price_ton, pos))
        except Exception:
            _pt = 0.0
        if _pt > 0 and usd:
            px = _pt * usd
    bal = 0.0
    dec = int(meta.get("decimals") or pos.get("token_decimals") or 9)
    spent = int(pos["spent_lamports"] or 0) / LAMPORTS
    tok = int(pos["amount_raw"] or 0) / (10 ** dec)
    worth = 0.0
    try:
        worth = float(await asyncio.to_thread(Pos.current_value, None, pos))
    except Exception:
        worth = 0.0
    if worth <= 0 and usd and px:
        worth = (tok * px / usd) * 0.975
    if worth <= 0:
        worth = spent
    try:
        gross = float(await asyncio.to_thread(Pos.current_gross, None, pos))
    except Exception:
        gross = 0.0
    pnl = ((gross - spent) / spent * 100) if (spent and gross > 0) else 0.0'''

assert s.count(old) == 1, "body"
s = s.replace(old, '''    async def _taxf():
        hit = _CURVE.get(mint)
        if hit and time.time() - hit[0] < 15:
            return hit[1]
        try:
            v = await asyncio.to_thread(Pos.curve_info, mint)
        except Exception:
            v = (0, 0.0)
        _CURVE[mint] = (time.time(), v)
        return v

    meta, usd, ex, _tl = await asyncio.gather(_meta(), _usd(), _ex(), _taxf())
    _tax, _liq_ton = _tl
    px = float(ex.get("price") or 0)
    bal = 0.0
    dec = int(meta.get("decimals") or pos.get("token_decimals") or 9)
    spent = int(pos["spent_lamports"] or 0) / LAMPORTS
    tok = int(pos["amount_raw"] or 0) / (10 ** dec)
    _pt0 = 0.0
    worth = 0.0
    gross = 0.0
    if usd and px > 0:
        gross = tok * px / usd
        worth = gross * 0.975
    if not worth:
        try:
            _pt0 = float(await asyncio.to_thread(Pos.current_price_ton, pos))
        except Exception:
            _pt0 = 0.0
        try:
            worth = float(await asyncio.to_thread(Pos.current_value, None, pos))
        except Exception:
            worth = 0.0
        try:
            gross = float(await asyncio.to_thread(Pos.current_gross, None, pos))
        except Exception:
            gross = 0.0
        if px <= 0 and _pt0 > 0 and usd:
            px = _pt0 * usd
        if worth <= 0 and usd and px:
            worth = (tok * px / usd) * 0.975
    if worth <= 0:
        worth = spent
    pnl = ((gross - spent) / spent * 100) if (spent and gross > 0) else 0.0''')

P.write_text(s, encoding="utf-8")
print("patched fast2")
