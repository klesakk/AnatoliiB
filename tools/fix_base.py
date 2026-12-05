import sys, os
sys.path.insert(0, "/opt/pumprdr")
os.chdir("/opt/pumprdr")
import config, db
import services.ton_trading as TT
cfg = config.load()
c = db.connect(cfg.db_path)
rows = c.execute("select p.id, p.mint, p.amount_raw, w.address from positions p"
                 " join wallets w on w.id = p.wallet_id"
                 " where p.status = 'open' and (w.chain = 'ton' or w.chain is null)").fetchall()
for r in rows:
    try:
        bal = TT.token_balance(r["address"], r["mint"])
    except Exception as e:
        print(r["id"], "bal err", e)
        continue
    amt = int(r["amount_raw"] or 0)
    b = max(0, bal - amt)
    c.execute("update positions set base_bal = ? where id = ?", (b, r["id"]))
    print("pos", r["id"], "bal", bal, "amt", amt, "base", b)
c.commit()
print("done", len(rows))
