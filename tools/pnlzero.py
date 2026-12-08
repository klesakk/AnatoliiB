#!/usr/bin/env python3
"""Не кэшировать PnL, когда цены нет."""
import pathlib, subprocess

P = pathlib.Path("tg.py")
PY = "./.venv/bin/python"
src = P.read_text(encoding="utf-8")

old = '''    _pc = _PNLC.get(pid)
    if _pc and time.time() - _pc[0] < 120:
        pnl = _pc[2]
    elif _e_ton0 > 0 and _pv > 0:
        if len(_PNLC) > 500:
            _PNLC.clear()
        _PNLC[pid] = (time.time(), " %s%.0f%%" % ("+" if pnl >= 0 else "", pnl), pnl)'''
new = '''    _pc = _PNLC.get(pid)
    if _pc and time.time() - _pc[0] < 120 and _pv > 0:
        pnl = _pc[2]
    if _pv > 0 and _e_ton0 > 0:
        if len(_PNLC) > 500:
            _PNLC.clear()
        _PNLC[pid] = (time.time(), " %s%.0f%%" % ("+" if pnl >= 0 else "", pnl), pnl)'''

assert new not in src, "уже есть"
n = src.count(old)
assert n == 1, "якорь: count=%d" % n
P.write_text(src.replace(old, new, 1), encoding="utf-8")
print("вставлено: без нулевого кэша")
subprocess.run([PY, "-m", "py_compile", "tg.py"], check=True)
print("py_compile ok")
