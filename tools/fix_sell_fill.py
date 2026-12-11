#!/usr/bin/env python3
"""Продажа: filled считается только по выплате, окно опроса длиннее.

Было: filled = paid + excess - out (то есть минус газ), окно 15 с,
при пустом окне — SwapError и -100% на карточке.
Стало: filled = выплата по op 0x474F86CF, до ~30 с; если опкода не увидели —
любой нерефандный приход; если сообщений нет вообще, но жетон ушёл с кошелька —
сделка считается состоявшейся.
"""
p = "services/ton_trading.py"
s = open(p, encoding="utf-8").read()

if '_dd_payout(row["address"], t0)' in s:
    print("already patched")
    raise SystemExit(0)

OLD = '''    filled = 0
    cur = before
    t0 = int(time.time()) - 1
    for _j in range(14):
        time.sleep(0.7 if _j < 7 else 1.2)
        try:
            cur = int(ton.balance(row["address"]) * NANO)
        except Exception:
            continue
        _paid = _dd_paid(row["address"], t0)
        if _paid > 0:
            filled = _paid + _dd_excess(row["address"], t0) - _dd_out(row["address"], t0)
            break
    if filled == 0 and cur > before:
        filled = cur - before
    if filled == 0:
        raise SwapError("TON не пришёл от продажи dedust")'''

NEW = '''    filled = 0
    cur = before
    t0 = int(time.time()) - 1
    # окно до ~30 с: выплата приходит позже прежних 15 с
    for _j in range(40):
        time.sleep(0.5 if _j < 20 else 1.0)
        _p = _dd_payout(row["address"], t0)
        if _p > 0:
            filled = _p
            break
        try:
            cur = int(ton.balance(row["address"]) * NANO)
        except Exception:
            pass
    if filled == 0:
        # опкод выплаты не увидели — берём любой нерефандный приход
        filled = _dd_in(row["address"], t0)
    if filled == 0:
        # сообщений нет вовсе: если жетон ушёл с кошелька, сделка состоялась
        left = -1
        try:
            left = token_balance(row["address"], mint)
        except Exception:
            left = -1
        if 0 <= left < have_tk:
            filled = max(1, cur - before)
    if filled == 0:
        raise SwapError("TON не пришёл от продажи")'''

assert s.count(OLD) == 2, "anchors: %d" % s.count(OLD)
s = s.replace(OLD, NEW)
assert s.count("TON не пришёл от продажи dedust") == 0
open(p, "w", encoding="utf-8").write(s)
print("patched: sell_dedust + sell_omni fill/poll")
