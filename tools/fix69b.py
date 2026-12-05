import sys, os
sys.path.insert(0, "/opt/pumprdr")
os.chdir("/opt/pumprdr")
import config, db
import services.ton_trading as TT
import services.positions as Pos
MINT = "EQAvlWFDxGF2lXm67y4yzC17wYKD9A0guwPkMs1gOsM__NOT"
cfg = config.load()
c = db.connect(cfg.db_path)
r = c.execute("select p.id, p.spent_lamports, w.address from positions p"
              " join wallets w on w.id = p.wallet_id"
              " where p.mint = ? and p.status = 'open' order by p.id desc limit 1", (MINT,)).fetchone()
if not r:
    print("no open")
    raise SystemExit(0)
spent = int(r["spent_lamports"] or 0)
bal = TT.token_balance(r["address"], MINT)
q = int(TT.quote_buy(MINT, spent)["ask_units"])
base = max(0, bal - q)
ep = Pos.entry_price(spent, q, 9)
c.execute("update positions set amount_raw = ?, amount_start = ?, entry_price = ?, base_bal = ? where id = ?",
          (q, q, ep, base, r["id"]))
c.commit()
v = c.execute("select id, amount_raw, amount_start, base_bal, entry_price, spent_lamports from positions where id = ?", (r["id"],)).fetchone()
print("ROW", dict(v))
out = int(TT.quote_sell(MINT, q)["ask_units"])
print("pnl_pct %.2f" % ((out - spent) * 100.0 / spent))
print("check v = bal - base =", bal - base)
