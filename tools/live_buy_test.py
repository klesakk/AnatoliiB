import sys, os
sys.path.insert(0, "/opt/pumprdr")
os.chdir("/opt/pumprdr")
import time
import config, db
import services.ton as ton
import services.ton_trading as TT
import services.engines as E

MODE = (sys.argv[1] if len(sys.argv) > 1 else "new").lower()
ME = "EQBuYMVee1RgRir5dwgszWXqzxab89DOXSkcDyCYP-1x9cmp"
NANO = 10_000_000
cfg = config.load()
c = db.connect(cfg.db_path)
row = None
for w in c.execute("SELECT * FROM wallets"):
    if (w["chain"] or "sol") == "ton" and ton.addr_friendly(w["address"]) == ton.addr_friendly(ME):
        row = w
        break
assert row is not None, "\u043a\u043e\u0448\u0435\u043b\u0451\u043a \u043d\u0435 \u043d\u0430\u0439\u0434\u0435\u043d"
wid, addr = row["id"], row["address"]
print("mode", MODE, "TON", round(ton.balance(addr), 4), flush=True)

mint = ""
for p in E._pump_feed():
    m = p["mint"]
    try:
        d = TT.bonding_data(m)
    except Exception:
        continue
    if int(d[1]) > 0 and int(d[3]) > 0:
        mint = m
        break
assert mint, "\u043d\u0435\u0442 \u0441\u0432\u0435\u0436\u0435\u0433\u043e \u043c\u0438\u043d\u0442\u0430 \u043d\u0430 \u043a\u0440\u0438\u0432\u043e\u0439"
print("mint", mint, flush=True)

base = TT.token_balance(addr, mint)
t0 = time.time()
if MODE == "old":
    r = TT.buy(c, cfg, wid, mint, NANO, 800)
else:
    r = TT.buy_curve(c, cfg, wid, mint, NANO, 800, quick=True)
print("send %.2fs" % (time.time() - t0), flush=True)

step = 2.0 if MODE == "old" else 0.7
rounds = 6 if MODE == "old" else 14
got = 0
t0 = time.time()
for _ in range(rounds):
    try:
        got = TT.token_balance(addr, mint) - base
    except Exception:
        got = 0
    if got > 0:
        break
    time.sleep(step)
print("filled %d in %.2fs" % (got, time.time() - t0), flush=True)
if got <= 0:
    print("NO TOKENS", flush=True)
    raise SystemExit(1)

time.sleep(1.5)
t0 = time.time()
s = TT.sell_curve(c, cfg, wid, mint, got, 200)
print("sell %.2fs out=%s" % (time.time() - t0, s.get("out_raw")), flush=True)
print("TON after", round(ton.balance(addr), 4), flush=True)
