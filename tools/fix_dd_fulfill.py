#!/usr/bin/env python3
"""DeDust: заполнить fulfill/reject в SwapParams.

Было: .store_address(None).store_address(None) -> addr_none, вольт не знает
куда вернуть остаток приложенного газа и сжигает его целиком.
Стало: оба адреса = кошелёк владельца, остаток приходит excess-ом (0xD53276DB).
"""
p = "services/ton_trading.py"
s = open(p, encoding="utf-8").read()

if "def _dd_params(who)" in s:
    print("already patched")
    raise SystemExit(0)

OLD = '''def _dd_params():
    from pytoniq_core import begin_cell
    cb = begin_cell().store_uint(0x2E1CFA82, 32).end_cell()
    return (begin_cell().store_uint(int(time.time()) + 600, 32)
            .store_address(None).store_address(None)
            .store_maybe_ref(None).store_maybe_ref(None).end_cell())'''

NEW = '''def _dd_payout(addr: str, t0: int) -> int:
    """Payout TON of a sell (op 0x474F86CF) after t0. Gas refunds are not income."""
    try:
        r = ton._get("/v2/blockchain/accounts/%s/transactions" % addr,
                     {"limit": 20}, 2, 0) or {}
    except Exception:
        return 0
    total = 0
    for t in (r.get("transactions") or []):
        if int(t.get("utime") or 0) < t0:
            continue
        im = t.get("in_msg") or {}
        if _dd_op(im) != 0x474F86CF:
            continue
        total += int(im.get("value") or 0)
    return total


def _dd_params(who):
    # deadline, fulfill, reject: оба адреса обязательны, иначе остаток газа
    # уходит в addr_none и сгорает вместо возврата excess-сообщением
    from pytoniq_core import begin_cell, Address
    me = Address(who)
    return (begin_cell().store_uint(int(time.time()) + 600, 32)
            .store_address(me).store_address(me)
            .store_maybe_ref(None).store_maybe_ref(None).end_cell())'''

assert s.count(OLD) == 1, "anchor _dd_params: %d" % s.count(OLD)
s = s.replace(OLD, NEW)

OLD2 = ".store_ref(_dd_params())"
assert s.count(OLD2) == 2, "call sites: %d" % s.count(OLD2)
s = s.replace(OLD2, '.store_ref(_dd_params(row["address"]))')

assert s.count("_dd_payout(") == 2
open(p, "w", encoding="utf-8").write(s)
print("patched: _dd_params(who), _dd_payout, 2 call sites")
