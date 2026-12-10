#!/usr/bin/env python3
import services.ton as ton
import services.ton_trading as TT

M = "EQAAFqOcEcj9auQLAb5WvbZUUl_f2TMzEMgzCm2J1OSW5kE9"
a = TT._dd_asset(M)
print("asset bits", a.begin_parse().remaining_bits, a.to_boc().hex())
try:
    st = TT.run_get_args(TT.DEDUST_FACTORY, "get_vault_address", [a])
    print("stack len", len(st or []))
    for it in st or []:
        print("  item", type(it).__name__, repr(getattr(it, "value", it))[:80])
except Exception as e:
    print("EXC", type(e).__name__, e)
try:
    st = TT.run_get_args(TT.DEDUST_FACTORY, "get_vault_address", [TT._dd_asset("")])
    print("native", [TT._dd_addr([it]) for it in (st or [])])
except Exception as e:
    print("EXC native", type(e).__name__, e)
