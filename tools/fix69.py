import sys, os
sys.path.insert(0, "/opt/pumprdr")
os.chdir("/opt/pumprdr")
import config, db
import services.ton_trading as TT
import services.positions as Pos
MINT = "EQAvlWFDxGF2lXm67y4yzC17wYKD9A0guwPkMs1gOsM__NOT"
cfg = config.load()
c = db.connect(cfg.db_path)
r = c.execute("select id, spent_lamports from positions where mint = ? and status = 'open' order by id desc limit 1", (MINT,)).fetchone()
if not r:
    print("no open")
    raise SystemExit(0)
spent = int(r["spent_lamports"] or 0)
q = int(TT.quote_buy(MINT, spent)["ask_units"])
ep = Pos.entry_price(spent, q, 9)
c.execute("update positions set amount_raw = ?, amount_start = ?, entry_price = ? where id = ?", (q, q, ep, r["id"]))
c.commit()
v = c.execute("select id, amount_raw, amount_start, entry_price, spent_lamports from positions where id = ?", (r["id"],)).fetchone()
print("FIXED", dict(v))
