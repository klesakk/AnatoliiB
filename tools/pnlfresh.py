#!/usr/bin/env python3
"""Карточка всегда считает PnL сама, кэш списка 120 -> 30."""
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

sub('''    _pc = _PNLC.get(pid)
    if _pc and time.time() - _pc[0] < 120 and _pv > 0:
        pnl = _pc[2]
    if _pv > 0 and _e_ton0 > 0:''',
'''    if _pv > 0 and _e_ton0 > 0:''',
"карточка без чтения кэша")

sub('''            if hit and time.time() - hit[0] < 120:
                return spent, hit[1], hit[2]''',
'''            if hit and time.time() - hit[0] < 30:
                return spent, hit[1], hit[2]''',
"кэш списка 30")

P.write_text(src, encoding="utf-8")
subprocess.run([PY, "-m", "py_compile", "tg.py"], check=True)
print("py_compile ok")
