#!/usr/bin/env python3
import pathlib, subprocess

N = pathlib.Path("services/tokeninfo.py")
PY = "./.venv/bin/python"
src = N.read_text(encoding="utf-8")
ONE = '''def trending(limit: int = 5) -> list:
    rows = sorted(_assets(), key=lambda x: -x["liq"])[:limit]
    return [{"symbol": r["symbol"], "mint": r["mint"], "liq": r["liq"], "chg": r["chg24"]}
            for r in rows]'''
TWO = ONE + "\n\n\n" + ONE
if TWO in src:
    N.write_text(src.replace(TWO, ONE, 1), encoding="utf-8")
    print("дубль удалён")
else:
    print("двух подряд нет, смотрю вручную")
subprocess.run([PY, "-m", "py_compile", "services/tokeninfo.py"], check=True)
print("py_compile ok")
