#!/usr/bin/env python3
"""Dump raw get-method results for a DeDust pool: exit codes and stack."""
import sys, asyncio
import services.ton as ton
import services.ton_trading as TT
from pytoniq_core import Address as PAddr

POOL = sys.argv[1] if len(sys.argv) > 1 else "EQDaE4MgJlrwX_SYM2p4NUwvQlvrw26-TILCleNwL0QkuS33"

acc = ton._get("/v2/accounts/%s" % ton.raw(POOL), None, 2, 0) or {}
print("status:", acc.get("status"), "| interfaces:", acc.get("interfaces"))
print("pool:", POOL)


def raw(method, args):
    loop, cli = TT._lite()
    return asyncio.run_coroutine_threadsafe(
        cli.run_get_method(PAddr(POOL), method, args), loop).result(20)


CASES = [
    ("get_reserves", []),
    ("get_assets", []),
    ("is_stable", []),
    ("get_trade_fee", []),
    ("estimate_swap_out", [TT._dd_asset(""), 20_000_000]),
    ("estimate_swap_out", [TT._dd_asset("EQAAFqOcEcj9auQLAb5WvbZUUl_f2TMzEMgzCm2J1OSW5kE9"), 20_000_000]),
]
for m, a in CASES:
    try:
        r = raw(m, a)
        code = r[0] if isinstance(r, tuple) else "?"
        st = r[1] if isinstance(r, tuple) and len(r) > 1 else r
        print("\n%s -> exit %s" % (m, code))
        for it in (st or []):
            v = getattr(it, "value", it)
            extra = ""
            try:
                extra = " type=%s bits=%s" % (type(v).__name__, v.begin_parse().remaining_bits)
            except Exception:
                pass
            print("   ", repr(v)[:120], extra)
    except Exception as e:
        print("\n%s -> ERR %r" % (m, e))
