#!/usr/bin/env python3
"""Единый источник PnL: карточка читает/пишет тот же кэш, что список."""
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

sub('''    if _e_ton0 > 0 and _pv > 0:
        pnl = (_pv / _e_ton0 - 1.0) * 100.0''',
'''    if _e_ton0 > 0 and _pv > 0:
        pnl = (_pv / _e_ton0 - 1.0) * 100.0
    _pc = _PNLC.get(pid)
    if _pc and time.time() - _pc[0] < 120:
        pnl = _pc[2]
    elif _e_ton0 > 0 and _pv > 0:
        if len(_PNLC) > 500:
            _PNLC.clear()
        _PNLC[pid] = (time.time(), " %s%.0f%%" % ("+" if pnl >= 0 else "", pnl), pnl)
    if spent:
        gross = spent * (1.0 + pnl / 100.0)
        worth = gross * 0.975''',
"общий кэш PnL")

sub('''    hit = _METRICS.get(key)
    if hit and time.time() - hit[0] < 20:
        return hit[1]''',
'''    hit = _METRICS.get(key)
    if hit and time.time() - hit[0] < 10:
        return hit[1]''',
"свежесть метрик")

P.write_text(src, encoding="utf-8")
subprocess.run([PY, "-m", "py_compile", "tg.py"], check=True)
print("py_compile ok")
