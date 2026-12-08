#!/usr/bin/env python3
"""Список: запасной расчёт через current_gross, чтобы не было прочерков."""
import pathlib, subprocess

P = pathlib.Path("tg.py")
PY = "./.venv/bin/python"
src = P.read_text(encoding="utf-8")
old = '''                if not cur_ton and _usd:
                    try:
                        cur_ton = float(TI.snapshot(p["mint"]).get("price") or 0) / _usd
                    except Exception:
                        cur_ton = 0.0
                ent = float(p["entry_price"] or 0)'''
new = '''                if not cur_ton and _usd:
                    try:
                        cur_ton = float(TI.snapshot(p["mint"]).get("price") or 0) / _usd
                    except Exception:
                        cur_ton = 0.0
                if not cur_ton:
                    try:
                        _a2 = float(p["amount_raw"] or 0) / (10 ** int(p["token_decimals"] or 9))
                        _g2 = float(Pos.current_gross(None, p) or 0)
                        if _g2 > 0 and _a2 > 0:
                            cur_ton = _g2 / _a2
                    except Exception:
                        cur_ton = 0.0
                ent = float(p["entry_price"] or 0)'''
assert new not in src, "уже есть"
assert src.count(old) == 1, "якорь: %d" % src.count(old)
P.write_text(src.replace(old, new, 1), encoding="utf-8")
print("вставлено: запасной расчёт")
subprocess.run([PY, "-m", "py_compile", "tg.py"], check=True)
print("py_compile ok")
