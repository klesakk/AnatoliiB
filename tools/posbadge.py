#!/usr/bin/env python3
"""Плашка «мало данных» только когда свечей нет."""
import pathlib, subprocess

P = pathlib.Path("services/chart.py")
PY = "./.venv/bin/python"
src = P.read_text(encoding="utf-8")
old = '        d.text((x0 + 12, y0 + 12), "мало данных · свечи собираются", font=_f(16), fill=soft)'
new = '''        if not _cndl:
            d.text((x0 + 12, y0 + 12), "мало данных · свечи собираются", font=_f(16), fill=soft)'''
assert new not in src, "уже есть"
assert src.count(old) == 1, "якорь: %d" % src.count(old)
P.write_text(src.replace(old, new, 1), encoding="utf-8")
print("вставлено: плашка под условием")
subprocess.run([PY, "-m", "py_compile", "services/chart.py"], check=True)
print("py_compile ok")
