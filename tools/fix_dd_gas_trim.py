#!/usr/bin/env python3
"""DeDust: убрать мёртвый газовый запас из отправки."""
p = "services/ton_trading.py"
s = open(p, encoding="utf-8").read()

if "DD_SELL_PAD" in s:
    print("already patched")
    raise SystemExit(0)

A1 = "DD_GAS = 90_000_000"
N1 = ("DD_GAS = 90_000_000\n"
      "DD_BUY_GAS = 75_000_000\n"
      "DD_SELL_PAD = 15_000_000")
assert s.count(A1) == 1, "DD_GAS: %d" % s.count(A1)
s = s.replace(A1, N1)

A2 = "value = nano + DD_GAS"
assert s.count(A2) == 1, "buy value: %d" % s.count(A2)
s = s.replace(A2, "value = nano + DD_BUY_GAS")

A3 = "DD_GAS + 50_000_000"
assert s.count(A3) == 2, "sell pad: %d" % s.count(A3)
s = s.replace(A3, "DD_GAS + DD_SELL_PAD")

open(p, "w", encoding="utf-8").write(s)
print("patched: buy 75M, sell pad 15M")
