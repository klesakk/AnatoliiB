import sys, os, time
sys.path.insert(0, "/opt/pumprdr")
os.chdir("/opt/pumprdr")
import config, db
import services.ton as ton
import services.ton_trading as TT
import services.positions as Pos

ME = "EQBuYMVee1RgRir5dwgszWXqzxab89DOXSkcDyCYP-1x9cmp"
MINT = "EQAvlWFDxGF2lXm67y4yzC17wYKD9A0guwPkMs1gOsM__NOT"
NANO = 10_000_000
cfg = config.load()
c = db.connect(cfg.db_path)
row = None
for w in c.execute("SELECT * FROM wallets"):
    if (w["chain"] or "sol") == "ton" and ton.addr_friendly(w["address"]) == ton.addr_friendly(ME):
        row = w
        break
assert row is not None, "wallet"
wid, addr = row["id"], row["address"]
print("is_curve", TT.is_curve(MINT), "TON", round(ton.balance(addr), 4), flush=True)
base = TT.token_balance(addr, MINT)
t0 = time.time()
r = TT.buy(c, cfg, wid, MINT, NANO, 800, quick=True)
print("send %.2fs" % (time.time() - t0), flush=True)

best, same = 0, 0
t0 = time.time()
for _ in range(30):
    try:
        have = TT.token_balance(addr, MINT) - base
    except Exception:
        have = 0
    if have > best:
        best, same = have, 0
    elif best > 0 and have == best:
        same += 1
        if same >= 2:
            break
    time.sleep(0.7)
print("filled %d in %.2fs" % (best, time.time() - t0), flush=True)
if best <= 0:
    print("NO TOKENS", flush=True)
    raise SystemExit(1)

dec = int(TT.token_meta(MINT).get("decimals") or 9)
ep = Pos.entry_price(NANO, best, dec)
cur = c.execute("INSERT INTO positions (wallet_id, mint, amount_raw, amount_start, spent_lamports,"
                " spent_start, entry_price, token_decimals, status) VALUES (?,?,?,?,?,?,?,?,'open')",
                (wid, MINT, best, best, NANO, NANO, ep, dec))
c.commit()
pid = cur.lastrowid
print("pos", pid, "entry", ep, flush=True)

time.sleep(1.0)
t0 = time.time()
s = TT.sell_pct(c, cfg, wid, MINT, 100, 400)
print("sell %.2fs out %s" % (time.time() - t0, s.get("out_raw")), flush=True)
c.execute("UPDATE positions SET status='closed', closed_at=datetime('now'), amount_raw='0' WHERE id=?", (pid,))
c.commit()
print("TON", round(ton.balance(addr), 4), flush=True)
