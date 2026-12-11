#!/usr/bin/env python3
"""DeDust sell: поднять запас газа — 15M мало, кошелёк падает в 709."""
p = "services/ton_trading.py"
s = open(p, encoding="utf-8").read()
OLD = "DD_SELL_PAD = 15_000_000"
assert s.count(OLD) == 1, "pad: %d" % s.count(OLD)
s = s.replace(OLD, "DD_SELL_PAD = 45_000_000")
open(p, "w", encoding="utf-8").write(s)
print("patched: DD_SELL_PAD = 45M")
