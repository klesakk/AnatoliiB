import pathlib

P = pathlib.Path("tg.py")
s = P.read_text(encoding="utf-8")

old = '''_EXC: dict = {}'''
assert s.count(old) == 1, "exc"
s = s.replace(old, '''_EXC: dict = {}
_CURVE: dict = {}''')

old = '''    async def _taxf():
        try:
            return await asyncio.to_thread(Pos.curve_info, mint)
        except Exception:
            return (0, 0.0)'''
assert s.count(old) == 1, "taxf"
s = s.replace(old, '''    async def _taxf():
        hit = _CURVE.get(mint)
        if hit and time.time() - hit[0] < 15:
            return hit[1]
        try:
            v = await asyncio.to_thread(Pos.curve_info, mint)
        except Exception:
            v = (0, 0.0)
        _CURVE[mint] = (time.time(), v)
        return v''')

old = '''    meta, usd, ex = await asyncio.gather(_meta(), _usd(), _ex())
    _pt0, _tl, worth, gross = await asyncio.gather(_pt0f(), _taxf(), _worthf(), _grossf())
    _tax, _liq_ton = _tl
    px = float(ex.get("price") or 0)
    if px <= 0 and _pt0 > 0 and usd:
        px = _pt0 * usd
    bal = 0.0
    dec = int(meta.get("decimals") or pos.get("token_decimals") or 9)
    spent = int(pos["spent_lamports"] or 0) / LAMPORTS
    tok = int(pos["amount_raw"] or 0) / (10 ** dec)
    if worth <= 0 and usd and px:
        worth = (tok * px / usd) * 0.975
    if worth <= 0:
        worth = spent
    pnl = ((gross - spent) / spent * 100) if (spent and gross > 0) else 0.0'''
assert s.count(old) == 1, "block"
s = s.replace(old, '''    meta, usd, ex, _tl = await asyncio.gather(_meta(), _usd(), _ex(), _taxf())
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
        _pt0, worth, gross = await asyncio.gather(_pt0f(), _worthf(), _grossf())
        if px <= 0 and _pt0 > 0 and usd:
            px = _pt0 * usd
    if worth <= 0:
        worth = spent
    pnl = ((gross - spent) / spent * 100) if (spent and gross > 0) else 0.0''')

P.write_text(s, encoding="utf-8")
print("patched fast")
