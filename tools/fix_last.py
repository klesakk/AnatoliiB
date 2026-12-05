import sys, os
sys.path.insert(0, "/opt/pumprdr")
os.chdir("/opt/pumprdr")
import config, db
import services.ton_trading as TT
import services.positions as Pos

LEFT = 67875892720
cfg = config.load()
c = db.connect(cfg.db_path)
r = c.execute("select p.id, p.amount_raw, p.spent_lamports, w.address from positions p"
              " join wallets w on w.id = p.wallet_id"
              " where p.mint = 'EQAvlWFDxGF2lXm67y4yzC17wYKD9A0guwPkMs1gOsM__NOT'"
              " and p.status = 'open' order by p.id desc limit 1").fetchone()
if not r:
    print("no open NOT")
    raise SystemExit(0)
have = TT.token_balance(r["address"], "EQAvlWFDxGF2lXm67y4yzC17wYKD9A0guwPkMs1gOsM__NOT")
amt = int(r["amount_raw"] or 0)
print("pos", r["id"], "amount", amt, "balance", have, flush=True)
if have >= int(amt * 0.95) and have - LEFT > 0:
    new = have - LEFT
    ep = Pos.entry_price(int(r["spent_lamports"] or 0), new, 9)
    c.execute("UPDATE positions SET amount_raw = ?, amount_start = ?, entry_price = ? WHERE id = ?",
              (new, new, ep, r["id"]))
    c.commit()
    print("fixed ->", new, "entry", ep, flush=True)
else:
    print("skip, balance not matching", flush=True)
