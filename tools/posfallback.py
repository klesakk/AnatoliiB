#!/usr/bin/env python3
"""screen_positions: current_price_ton первым, snapshot только при нуле."""
import pathlib, subprocess

P = pathlib.Path("tg.py")
PY = "./.venv/bin/python"
src = P.read_text(encoding="utf-8")

old = '''                cur_ton = float(Pos.current_price_ton(p) or 0)
                ent = float(p["entry_price"] or 0)'''
new = '''                cur_ton = float(Pos.current_price_ton(p) or 0)
                if not cur_ton and _usd:
                    try:
                        cur_ton = float(TI.snapshot(p["mint"]).get("price") or 0) / _usd
                    except Exception:
                        cur_ton = 0.0
                ent = float(p["entry_price"] or 0)'''

assert new not in src, "уже есть"
n = src.count(old)
assert n == 1, "якорь: count=%d" % n
P.write_text(src.replace(old, new, 1), encoding="utf-8")
print("вставлено: запасной источник")
subprocess.run([PY, "-m", "py_compile", "tg.py"], check=True)
print("py_compile ok")
