#!/usr/bin/env python3
"""pytoniq Address exposes hash_part, not hash."""
import pathlib, subprocess

p = pathlib.Path("services/ton_trading.py")
s = p.read_text(encoding="utf-8")
new = ".store_bytes(getattr(a, \"hash_part\", None) or a.hash).end_cell())"
if new in s:
    print("уже есть")
else:
    old = ".store_bytes(a.hash).end_cell())"
    assert s.count(old) == 1, s.count(old)
    s = s.replace(old, new, 1)
    p.write_text(s, encoding="utf-8")
    print("исправлено")
subprocess.run(["./.venv/bin/python", "-m", "py_compile", "services/ton_trading.py"], check=True)
print("py_compile ok")
