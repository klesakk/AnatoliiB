#!/usr/bin/env python3
import services.ton_trading as TT

POOL = "EQA0GIj1YIwcp0VjyJkncmssKI72XrJC__lNrNACiR-cuU9D"
for m in ("get_reserves", "get_assets", "is_stable", "get_trade_fee",
          "get_jetton_data", "get_wallet_data"):
    try:
        st = TT.run_get_args(POOL, m, [])
        print(m, "ok", [repr(getattr(i, "value", i))[:40] for i in (st or [])])
    except Exception as e:
        print(m, "ERR", str(e)[-60:])
