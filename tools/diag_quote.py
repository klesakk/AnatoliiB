import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import sys as _s
import services.ton_trading as TT

mint = _s.argv[1]
print("is_curve", TT.is_curve(mint))
try:
    print("presale", TT.presale_of(mint))
except Exception as e:
    print("presale err", repr(e)[:80])
try:
    d = TT.bonding_data(mint)
    print("bonding", d[:8])
except Exception as e:
    print("no curve:", repr(e)[:60])
for amt in (20_000_000, 250_000_000):
    try:
        q = TT.quote_buy(mint, amt)
        print("quote", amt, "ask", q["ask_units"], "min_out", q["min_out"],
              "value", q["value"], "ver", q["ver"])
    except Exception as e:
        print("quote", amt, "fail", repr(e)[:120])
