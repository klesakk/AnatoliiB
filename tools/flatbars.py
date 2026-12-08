#!/usr/bin/env python3
import pathlib, subprocess

P = pathlib.Path("services/chart.py")
PY = "./.venv/bin/python"
src = P.read_text(encoding="utf-8")
pairs = [("if _hh > _ll > 0 and _oo > 0 and _cc > 0:", "if _hh >= _ll > 0 and _oo > 0 and _cc > 0:"),
         ("if _h > _l > 0 and _o > 0 and _c > 0:", "if _h >= _l > 0 and _o > 0 and _c > 0:")]
for old, new in pairs:
    assert src.count(old) == 1, "%s -> %d" % (old, src.count(old))
    src = src.replace(old, new, 1)
    print("вставлено:", new.split(" and")[0])
P.write_text(src, encoding="utf-8")
subprocess.run([PY, "-m", "py_compile", "services/chart.py"], check=True)
print("py_compile ok")
