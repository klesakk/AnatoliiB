import sys, os
sys.path.insert(0, "/opt/pumprdr")
os.chdir("/opt/pumprdr")
import config, db
import services.ton_trading as TT
import services.positions as Pos
IDS = [32, 33, 34, 38, 39, 40, 61, 62, 63, 64, 65, 66]
cfg = config.load()
c = db.connect(cfg.db_path)
for pid in IDS:
    r = c.execute("select p.id, p.mint, p.amount_raw, p.spent_lamports, w.address from positions p"
                  " join wallets w on w.id = p.wallet_id where p.id = ?", (pid,)).fetchone()
    if not r:
        print(pid, "no row")
        continue
    amt = int(r["amount_raw"] or 0)
    spent = int(r["spent_lamports"] or 0)
    if amt <= 0 or spent <= 0:
        print(pid, "skip", amt, spent)
        continue
    try:
        dec = int(TT.token_meta(r["mint"]).get("decimals") or 9)
    except Exception:
        dec = 9
    ep = Pos.entry_price(spent, amt, dec)
    try:
        base = max(0, TT.token_balance(r["address"], r["mint"]) - amt)
    except Exception:
        base = 0
    c.execute("update positions set entry_price = ?, token_decimals = ?, base_bal = ? where id = ?",
              (ep, dec, base, pid))
    print(pid, "entry", ep, "base", base)
c.commit()
print("done")
