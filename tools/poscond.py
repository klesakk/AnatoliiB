#!/usr/bin/env python3
"""Рисовать график всегда, когда есть цена, даже без истории и входа."""
import pathlib, subprocess

P = pathlib.Path("services/chart.py")
PY = "./.venv/bin/python"
src = P.read_text(encoding="utf-8")
old = "    if chart or (entry_px > 0 and price_px > 0):"
new = "    if chart or price_px > 0 or entry_px > 0:"
assert new not in src, "уже есть"
assert src.count(old) == 1, "якорь: %d" % src.count(old)
P.write_text(src.replace(old, new, 1), encoding="utf-8")
print("вставлено: условие по цене")
subprocess.run([PY, "-m", "py_compile", "services/chart.py"], check=True)
print("py_compile ok")
