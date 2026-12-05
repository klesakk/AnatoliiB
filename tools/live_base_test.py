import sys, os, time
sys.path.insert(0, "/opt/pumprdr")
os.chdir("/opt/pumprdr")
import config, db
import services.ton_trading as TT
import services.positions as Pos
MINT = "EQAvlWFDxGF2lXm67y4yzC17wYKD9A0guwPkMs1gOsM__NOT"
cfg = config.load()
c = db.connect(cfg.db_path)
r = c.execute("select p.id, p.wallet_id, p.amount_raw, p.spent_lamports, w.address from positions p"
              " join wallets w on w.id = p.wallet_id where p.mint = ? and p.status = 'open'"
              " order by p.id desc limit 1", (MINT,)).fetchone()
if r and int(r["amount_raw"] or 0) > 0:
    t = time.time()
    res = TT.sell_pct(c, cfg, r["wallet_id"], MINT, 100, 300)
    dt = time.time() - t
    out = int(res.get("out_raw") or 0)
    c.execute("update positions set status = 'closed', closed_at = datetime('now'),"
              " amount_raw = '0', pnl_lamports = ? where id = ?",
              (out - int(r["spent_lamports"] or 0), r["id"]))
    c.commit()
    print("SELL pos", r["id"], "in %.2fs out" % dt, out, flush=True)
time.sleep(2)
wid = r["wallet_id"]
addr = c.execute("select address from wallets where id = ?", (wid,)).fetchone()["address"]
base = TT.token_balance(addr, MINT)
print("BASE", base, flush=True)
spent = 10000000
t = time.time()
if TT.is_curve(MINT):
    res = TT.buy_curve(c, cfg, wid, MINT, spent, 300, quick=True)
else:
    res = TT.buy(c, cfg, wid, MINT, spent, 300, quick=True)
print("SENT %.2fs" % (time.time() - t), res.get("hash") or res.get("wallet"), flush=True)
best, same = 0, 0
for _ in range(40):
    v = TT.token_balance(addr, MINT) - base
    if v > best:
        best, same = v, 0
    elif best > 0 and v == best:
        same += 1
        if same >= 2:
            break
    time.sleep(0.5)
print("FILL %.2fs amount" % (time.time() - t), best, flush=True)
if best <= 0:
    print("NO FILL")
    raise SystemExit(0)
ep = Pos.entry_price(spent, best, 9)
c.execute("insert into positions (wallet_id, mint, amount_raw, amount_start, spent_lamports,"
          " spent_start, status, base_bal, entry_price) values (?,?,?,?,?,?,'open',?,?)",
          (wid, MINT, best, best, spent, spent, base, ep))
c.commit()
pid = c.execute("select last_insert_rowid()").fetchone()[0]
print("POS", pid, "entry", ep, flush=True)
time.sleep(12)
out = int(TT.quote_sell(MINT, best)["ask_units"])
print("PNL %.2f%%" % ((out - spent) * 100.0 / spent), flush=True)
print("bal-base", TT.token_balance(addr, MINT) - base, "vs", best, flush=True)
