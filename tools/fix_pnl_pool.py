#!/usr/bin/env python3
"""PnL: цена и стоимость из пула DeDust, а не из внешнего снапшота."""
p = "services/positions.py"
s = open(p, encoding="utf-8").read()

if "_dd_quote(_p, mint, mint, amt)" in s:
    print("already patched")
    raise SystemExit(0)

A1 = '''        if TT.is_curve(mint):
            return TT.quote_sell_curve(mint, amt)["net"] / 1e9
    except Exception:
        pass'''
N1 = '''        if TT.is_curve(mint):
            return TT.quote_sell_curve(mint, amt)["net"] / 1e9
    except Exception:
        pass
    try:
        if TT._venue(mint) == "dedust":
            _p = TT.dedust_pool(mint)
            if _p:
                return TT._dd_quote(_p, mint, mint, amt) / 1e9
    except Exception:
        pass'''
assert s.count(A1) == 1, "value anchor: %d" % s.count(A1)
s = s.replace(A1, N1)

A2 = '''        if TT.is_curve(mint):
            return TT.quote_sell_curve(mint, amt)["gross"] / 1e9
    except Exception:
        pass'''
N2 = '''        if TT.is_curve(mint):
            return TT.quote_sell_curve(mint, amt)["gross"] / 1e9
    except Exception:
        pass
    try:
        if TT._venue(mint) == "dedust":
            _p = TT.dedust_pool(mint)
            if _p:
                return TT._dd_quote(_p, mint, mint, amt) / 1e9
    except Exception:
        pass'''
assert s.count(A2) == 1, "gross anchor: %d" % s.count(A2)
s = s.replace(A2, N2)
open(p, "w", encoding="utf-8").write(s)

p = "tg.py"
s = open(p, encoding="utf-8").read()
A3 = '''    if usd and px > 0:
        gross = tok * px / usd
        worth = gross * 0.975'''
N3 = '''    # котировка пула важнее снапшота: по dedust-токенам он отстаёт в разы
    _gq = 0.0
    try:
        _gq = float(await asyncio.to_thread(Pos.current_gross, None, pos) or 0)
    except Exception:
        _gq = 0.0
    if _gq > 0:
        gross = _gq
        worth = gross * 0.975
    if usd and px > 0 and gross <= 0:
        gross = tok * px / usd
        worth = gross * 0.975'''
assert s.count(A3) == 1, "worth anchor: %d" % s.count(A3)
s = s.replace(A3, N3)

A4 = '''    _fresh = _age < 120
    if _fresh and _e_ton0 > 0:
        _pv = _e_ton0'''
N4 = '''    _fresh = _age < 120
    if _fresh and _e_ton0 > 0:
        _pv = _e_ton0
    if (not _fresh) and tok > 0 and gross > 0:
        _pv = gross / tok'''
assert s.count(A4) == 1, "fresh anchor: %d" % s.count(A4)
s = s.replace(A4, N4)
open(p, "w", encoding="utf-8").write(s)
print("patched: pool price in pnl, dedust gross in positions")
