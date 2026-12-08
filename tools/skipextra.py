#!/usr/bin/env python3
"""Не звать dexscreener для токена на кривой; ttl bonding_data 3 -> 5."""
import pathlib, subprocess

T = pathlib.Path("tg.py")
N = pathlib.Path("services/ton_trading.py")
PY = "./.venv/bin/python"
t = T.read_text(encoding="utf-8")
n = N.read_text(encoding="utf-8")

old = '''    meta, usd = await asyncio.gather(_meta(), _usd())
    try:
        ex = await asyncio.wait_for(_ex(), 2.0)
    except Exception:
        ex = (_EXC.get(mint) or (0, {}))[1] or {}'''
new = '''    meta, usd = await asyncio.gather(_meta(), _usd())
    if (TT._CURVE_C.get(mint) or (0, False))[1]:
        ex = (_EXC.get(mint) or (0, {}))[1] or {}
    else:
        try:
            ex = await asyncio.wait_for(_ex(), 2.0)
        except Exception:
            ex = (_EXC.get(mint) or (0, {}))[1] or {}'''
assert new not in t, "уже есть"
assert t.count(old) == 1, "якорь extra: %d" % t.count(old)
T.write_text(t.replace(old, new, 1), encoding="utf-8")
print("вставлено: пропуск extra на кривой")

old2 = 'def bonding_data(mint: str, ttl: float = 3.0) -> list:'
assert n.count(old2) == 1, "якорь ttl: %d" % n.count(old2)
N.write_text(n.replace(old2, 'def bonding_data(mint: str, ttl: float = 5.0) -> list:', 1), encoding="utf-8")
print("вставлено: ttl 5")

for f in ("tg.py", "services/ton_trading.py"):
    subprocess.run([PY, "-m", "py_compile", f], check=True)
print("py_compile ok")
