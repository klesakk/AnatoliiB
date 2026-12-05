import sys, os, time
sys.path.insert(0, "/opt/pumprdr")
os.chdir("/opt/pumprdr")
import config, db
import services.ton_trading as TT
import services.orders as O
MINT = "EQAvlWFDxGF2lXm67y4yzC17wYKD9A0guwPkMs1gOsM__NOT"
cfg = config.load()
c = db.connect(cfg.db_path)
r = c.execute("select p.id, p.wallet_id, p.amount_raw, p.spent_lamports from positions p"
              " where p.mint = ? and p.status = 'open' order by p.id desc limit 1", (MINT,)).fetchone()
if r and int(r["amount_raw"] or 0) > 0:
    res = TT.sell_pct(c, cfg, r["wallet_id"], MINT, 100, 300)
    out = int(res.get("out_raw") or 0)
    c.execute("update positions set status = 'closed', closed_at = datetime('now'),"
              " amount_raw = '0', pnl_lamports = ? where id = ?",
              (out - int(r["spent_lamports"] or 0), r["id"]))
    c.commit()
    print("closed", r["id"], "out", out, flush=True)
wid = r["wallet_id"]
try:
    cid = c.execute("select client_id from wallets where id = ?", (wid,)).fetchone()["client_id"]
except Exception:
    cid = None
if not cid:
    cid = c.execute("select id from clients limit 1").fetchone()["id"]
oid = O.add(c, cid, wid, MINT, "buy", "below", 0.0005, "NOT", lamports=5000000)
print("ORDER", oid, "client", cid, "wallet", wid, flush=True)
print(dict(c.execute("select * from orders where id = ?", (oid,)).fetchone()), flush=True)
