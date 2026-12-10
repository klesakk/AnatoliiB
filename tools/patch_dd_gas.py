#!/usr/bin/env python3
"""DD_GAS: 0.05 TON is enough (observed 0.0025), 0.2 blocked a 0.19 wallet."""
import pathlib, subprocess

p = pathlib.Path("services/ton_trading.py")
s = p.read_text(encoding="utf-8")
old, new = "DD_GAS = 200_000_000", "DD_GAS = 50_000_000"
assert s.count(old) == 1, s.count(old)
s = s.replace(old, new, 1)
p.write_text(s, encoding="utf-8")
subprocess.run(["./.venv/bin/python", "-m", "py_compile", "services/ton_trading.py"], check=True)
print("py_compile ok")
