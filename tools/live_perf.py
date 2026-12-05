import sys, os, time
sys.path.insert(0, "/opt/pumprdr")
os.chdir("/opt/pumprdr")
import config, db
import services.ton as ton
import services.ton_trading as TT
import services.engines as E

ME = "EQBuYMVee1RgRir5dwgszWXqzxab89DOXSkcDyCYP-1x9cmp"
NANO = 10_000_000
CYCLES = int(sys.argv[1]) if len(sys.argv) > 1 else 2
cfg = config.load()
c = db.connect(cfg.db_path)
row = None
for w in c.execute("SELECT * FROM wallets"):
    if (w["chain"] or "sol") == "ton" and ton.addr_friendly(w["address"]) == ton.addr_friendly(ME):
        row = w
        break
assert row is not None, "wallet"
wid, addr = row["id"], row["address"]
print("TON", round(ton.balance(addr), 4), flush=True)

cands = []
for p in E._pump_feed():
    m = p["mint"]
    if m in cands:
        continue
    try:
        d = TT.bonding_data(m)
    except Exception:
        continue
    if int(d[1]) > 0 and int(d[3]) > 0:
        cands.append(m)
print("cands", len(cands), flush=True)

res = []
for i, mint in enumerate(cands[:CYCLES], 1):
    base = TT.token_balance(addr, mint)
    t0 = time.time()
    try:
        TT.buy_curve(c, cfg, wid, mint, NANO, 800, quick=True)
        tb = round(time.time() - t0, 2)
    except Exception as e:
        print("cycle", i, "buy err", str(e)[:90], flush=True)
        res.append((i, -1, -1, -1))
        continue
    got = 0
    t0 = time.time()
    for _ in range(20):
        try:
            got = TT.token_balance(addr, mint) - base
        except Exception:
            got = 0
        if got > 0:
            break
        time.sleep(0.6)
    tf = round(time.time() - t0, 2)
    print("cycle", i, "send", tb, "fill", tf, "got", got, flush=True)
    ts = -1
    if got > 0:
        time.sleep(1.0)
        t0 = time.time()
        try:
            s = TT.sell_curve(c, cfg, wid, mint, got, 400)
            ts = round(time.time() - t0, 2)
            print("cycle", i, "sell", ts, "out", s.get("out_raw"), flush=True)
        except Exception as e:
            print("cycle", i, "sell err", str(e)[:90], flush=True)
    res.append((i, tb, tf, ts))
    time.sleep(1.0)

print("---", flush=True)
for i, tb, tf, ts in res:
    print("cycle %d send=%s fill=%s sell=%s" % (i, tb, tf, ts), flush=True)
print("TON end", round(ton.balance(addr), 4), flush=True)
