import sys, os
sys.path.insert(0, "/opt/pumprdr")
os.chdir("/opt/pumprdr")
import config, db
import services.ton_trading as TT
cfg = config.load()
c = db.connect(cfg.db_path)
r = c.execute("select * from positions where id = 69").fetchone()
print("ROW", dict(r))
w = c.execute("select address from wallets where id = ?", (r["wallet_id"],)).fetchone()
print("WALLET", w["address"])
try:
    print("BAL", TT.token_balance(w["address"], r["mint"]))
except Exception as e:
    print("BAL ERR", e)
for f in ("is_curve", "presale_of", "bonding_data"):
    try:
        print(f, getattr(TT, f)(r["mint"]))
    except Exception as e:
        print(f, "ERR", e)
try:
    print("QUOTE_BUY_0.03", TT.quote_buy(r["mint"], 30000000))
except Exception as e:
    print("QB ERR", e)
try:
    print("QUOTE_SELL_ALL", TT.quote_sell(r["mint"], int(r["amount_raw"] or 0)))
except Exception as e:
    print("QS ERR", e)
for x in c.execute("select id, amount_raw, spent_lamports, entry_price, status, closed_at, pnl_lamports from positions where mint = ? order by id desc limit 6", (r["mint"],)):
    print("P", dict(x))
