#!/usr/bin/env python3
"""pos_metrics: тот же порядок цены, что в списке; PnL не схлопывается в 0."""
import pathlib, subprocess

P = pathlib.Path("tg.py")
PY = "./.venv/bin/python"
src = P.read_text(encoding="utf-8")

def sub(old, new, tag):
    global src
    if new in src:
        print("уже есть:", tag); return
    n = src.count(old)
    assert n == 1, "якорь %s: count=%d" % (tag, n)
    src = src.replace(old, new, 1)
    print("вставлено:", tag)

sub('    px = float(ex.get("price") or 0)',
'''    _pv = 0.0
    try:
        _pv = float(await asyncio.to_thread(Pos.current_price_ton, pos) or 0)
    except Exception:
        _pv = 0.0
    if _pv <= 0:
        try:
            _sn = float((await asyncio.to_thread(TI.snapshot, mint) or {}).get("price") or 0)
        except Exception:
            _sn = 0.0
        if _sn > 0 and usd:
            _pv = _sn / usd
    px = (_pv * usd) if _pv > 0 else float(ex.get("price") or 0)''',
"цепочка цены")

sub('''    _pv = 0.0
    try:
        _pv = float(await asyncio.to_thread(Pos.current_price_ton, pos))
    except Exception:
        _pv = 0.0
    _e_ton0 = (spent / tok) if tok else 0.0
    if _pv <= 0 and worth > 0 and tok:
        _pv = worth / tok''',
'''    _e_ton0 = (spent / tok) if tok else 0.0
    if _pv <= 0 and worth > 0 and tok and gross > 0:
        _pv = worth / tok''',
"защита PnL")

sub('           "entry_ton": (spent / tok) if tok else 0.0,',
    '           "entry_ton": float((spent / tok) if tok else 0.0),', "entry float")

sub('           "px_ton": _pv or _pt0 or ((px / usd) if (usd and px) else 0.0),',
    '           "px_ton": float(_pv or _pt0 or ((px / usd) if (usd and px) else 0.0) or 0),',
    "px float")

P.write_text(src, encoding="utf-8")
subprocess.run([PY, "-m", "py_compile", "tg.py"], check=True)
print("py_compile ok")
