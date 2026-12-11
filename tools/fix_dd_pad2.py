#!/usr/bin/env python3
"""DeDust sell: запас 45M избыточен, фактическая потребность 124.2M."""
p = "services/ton_trading.py"
s = open(p, encoding="utf-8").read()
OLD = "DD_SELL_PAD = 45_000_000"
assert s.count(OLD) == 1, "pad: %d" % s.count(OLD)
s = s.replace(OLD, "DD_SELL_PAD = 38_000_000")
open(p, "w", encoding="utf-8").write(s)
print("patched: DD_SELL_PAD = 38M")
