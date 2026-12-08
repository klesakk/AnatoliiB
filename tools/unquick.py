#!/usr/bin/env python3
"""Покупка: вернуть проверку результата (без quick), карточка всё равно в фоне."""
import pathlib, subprocess

P = pathlib.Path("tg.py")
PY = "./.venv/bin/python"
src = P.read_text(encoding="utf-8")
old = 'r = TT.buy(c, cfg, wid, mint, lamports, slip, quick=True)'
new = 'r = TT.buy(c, cfg, wid, mint, lamports, slip)'
assert new not in src, "уже есть"
assert src.count(old) == 1, "якорь: %d" % src.count(old)
P.write_text(src.replace(old, new, 1), encoding="utf-8")
print("вставлено: без quick")
subprocess.run([PY, "-m", "py_compile", "tg.py"], check=True)
print("py_compile ok")
