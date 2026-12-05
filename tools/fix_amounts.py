import sys, os
sys.path.insert(0, "/opt/pumprdr")
os.chdir("/opt/pumprdr")
import config, db
import services.ton_trading as TT
import services.positions as Pos

cfg = config.load()
c = db.connect(cfg.db_path)
rows = c.execute("SELECT p.id, p.mint, p.amount_raw, p.spent_lamports, p.token_decimals,"
                 " w.address FROM positions p JOIN wallets w ON w.id = p.wallet_id"
                 " WHERE p.status = 'open' AND COALESCE(w.chain,'sol') = 'ton'").fetchall()
for r in rows:
    try:
        have = TT.token_balance(r["address"], r["mint"])
    except Exception as e:
        print("pos", r["id"], "read err", str(e)[:50], flush=True)
        continue
    old = int(r["amount_raw"] or 0)
    if have <= 0:
        print("pos", r["id"], "balance 0, skip", flush=True)
        continue
    if have == old:
        print("pos", r["id"], "ok", old, flush=True)
        continue
    try:
        dec = int(TT.token_meta(r["mint"]).get("decimals") or 9)
    except Exception:
        dec = int(r["token_decimals"] or 9)
    ep = Pos.entry_price(int(r["spent_lamports"] or 0), have, dec)
    c.execute("UPDATE positions SET amount_raw = ?, amount_start = ?, entry_price = ?,"
              " token_decimals = ?, peak_price = NULL WHERE id = ?",
              (have, have, ep, dec, r["id"]))
    c.commit()
    print("pos", r["id"], "fixed", old, "->", have, flush=True)
