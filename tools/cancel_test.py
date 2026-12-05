import sys, os, time
sys.path.insert(0, "/opt/pumprdr")
os.chdir("/opt/pumprdr")
import config, db
import services.orders as O
MINT = "EQAvlWFDxGF2lXm67y4yzC17wYKD9A0guwPkMs1gOsM__NOT"
cfg = config.load()
c = db.connect(cfg.db_path)
w = c.execute("select id, client_id from wallets where id = 10").fetchone()
oid = O.add(c, w["client_id"], w["id"], MINT, "buy", "below", 0.00005, "NOT", lamports=5000000)
print("ORDER", oid, flush=True)
time.sleep(80)
r = c.execute("select id, status from orders where id = ?", (oid,)).fetchone()
print("after tick:", dict(r) if r else None, flush=True)
O.delete(c, w["client_id"], oid)
r2 = c.execute("select id from orders where id = ?", (oid,)).fetchone()
print("after delete:", dict(r2) if r2 else "gone", flush=True)
