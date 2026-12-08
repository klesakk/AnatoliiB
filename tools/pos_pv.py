#!/usr/bin/env python3
"""Если _pv не получен — взять из px/usd или _pt0, затем считать PnL."""
import pathlib, subprocess

P = pathlib.Path("tg.py")
PY = "./.venv/bin/python"
src = P.read_text(encoding="utf-8")
old = '''    if _e_ton0 > 0 and _pv > 0:
        pnl = (_pv / _e_ton0 - 1.0) * 100.0'''
new = '''    if _pv <= 0:
        try:
            _pv = float(_pt0 or ((px / usd) if (usd and px) else 0.0) or 0.0)
        except Exception:
            _pv = 0.0
    if _e_ton0 > 0 and _pv > 0:
        pnl = (_pv / _e_ton0 - 1.0) * 100.0'''
assert new not in src, "уже есть"
assert src.count(old) == 1, "якорь: %d" % src.count(old)
P.write_text(src.replace(old, new, 1), encoding="utf-8")
print("вставлено: запасная цена для PnL")
subprocess.run([PY, "-m", "py_compile", "tg.py"], check=True)
print("py_compile ok")
