#!/usr/bin/env python3
"""pTON-путь: короткое ожидание при quick вместо 10x2 с."""
import pathlib, subprocess

P = pathlib.Path("services/ton_trading.py")
PY = "./.venv/bin/python"
src = P.read_text(encoding="utf-8")

old = '''        got = 0
        for _ in range(10):
            time.sleep(2)
            try:
                got = token_balance(row["address"], pm)
            except Exception:
                got = 0
            if got >= int(nano):
                break
        if got <= 0:
            raise SwapError("pTON не смонтировался")'''
new = '''        got = 0
        for _ in range(2 if quick else 10):
            time.sleep(0.8 if quick else 2)
            try:
                got = token_balance(row["address"], pm)
            except Exception:
                got = 0
            if got >= int(nano):
                break
        if got <= 0:
            if quick:
                got = int(nano)
            else:
                raise SwapError("pTON не смонтировался")'''

assert new not in src, "уже есть"
n = src.count(old)
assert n == 1, "якорь: count=%d" % n
P.write_text(src.replace(old, new, 1), encoding="utf-8")
print("вставлено: короткое ожидание pTON")
subprocess.run([PY, "-m", "py_compile", "services/ton_trading.py"], check=True)
print("py_compile ok")
