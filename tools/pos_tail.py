#!/usr/bin/env python3
"""Последняя точка линии — всегда текущая цена, а не устаревший сэмпл."""
import pathlib, subprocess

P = pathlib.Path("services/chart.py")
PY = "./.venv/bin/python"
src = P.read_text(encoding="utf-8")
old = '''        if _b > 0 and vals:
            vals[-1] = _b'''
new = '''        if _b > 0:
            if not vals:
                vals = [(_a or _b), _b]
            elif abs(vals[-1] - _b) > _b * 0.0005:
                vals.append(_b)
            else:
                vals[-1] = _b'''
assert new not in src, "уже есть"
assert src.count(old) == 1, "якорь: %d" % src.count(old)
P.write_text(src.replace(old, new, 1), encoding="utf-8")
print("вставлено: хвост по цене")
subprocess.run([PY, "-m", "py_compile", "services/chart.py"], check=True)
print("py_compile ok")
