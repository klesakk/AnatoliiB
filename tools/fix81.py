import sys, os
sys.path.insert(0, "/opt/pumprdr")
os.chdir("/opt/pumprdr")
import config, db
import services.ton_trading as TT
import services.positions as Pos
cfg = config.load()
c = db.connect(cfg.db_path)
r = c.execute("select p.id, p.mint, p.amount_start, p.spent_lamports, w.address from positions p"
              " join wallets w on w.id = p.wallet_id where p.id = 81").fetchone()
amt = int(r["amount_start"] or 0)
spent = int(r["spent_lamports"] or 0)
bal = TT.token_balance(r["address"], r["mint"])
base = max(0, bal - amt)
ep = Pos.entry_price(spent, amt, 9)
c.execute("update positions set amount_raw = ?, base_bal = ?, entry_price = ? where id = 81",
          (amt, base, ep))
c.commit()
print("amt", amt, "base", base, "entry", ep)
out = int(TT.quote_sell(r["mint"], amt)["ask_units"])
print("pnl %.2f%%" % ((out - spent) * 100.0 / spent))
