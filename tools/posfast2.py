#!/usr/bin/env python3
"""Карточка кривой позиции: без resolve/свечей по сети, extra с бюджетом 2 с."""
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

sub('    meta, usd, ex = await asyncio.gather(_meta(), _usd(), _ex())',
'''    meta, usd = await asyncio.gather(_meta(), _usd())
    try:
        ex = await asyncio.wait_for(_ex(), 2.0)
    except Exception:
        ex = (_EXC.get(mint) or (0, {}))[1] or {}''',
"бюджет extra")

sub('''            try:
                pool = ex.get("pair") or await asyncio.wait_for(
                    asyncio.to_thread(CH.resolve, mint, "ton"), 3.0)
            except Exception:
                pool = ex.get("pair") or ""
            def _smp0():
                _c0 = _conn()
                try:
                    return Pos.candles_from_samples(_c0, mint, int(tf))
                finally:
                    _c0.close()
            _s0 = await asyncio.to_thread(_smp0)
            if len(_s0) >= 2:
                data = _s0
            else:''',
'''            def _smp0():
                _c0 = _conn()
                try:
                    return Pos.candles_from_samples(_c0, mint, int(tf))
                finally:
                    _c0.close()
            _s0 = await asyncio.to_thread(_smp0)
            pool = ex.get("pair") or ""
            if not pool:
                data = _s0
            elif len(_s0) >= 2:
                data = _s0
            else:
                try:
                    pool = await asyncio.wait_for(
                        asyncio.to_thread(CH.resolve, mint, "ton"), 3.0)
                except Exception:
                    pool = ""''',
"без resolve на кривой")

P.write_text(src, encoding="utf-8")
subprocess.run([PY, "-m", "py_compile", "tg.py"], check=True)
print("py_compile ok")
