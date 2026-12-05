import sys, os, time
sys.path.insert(0, "/opt/pumprdr")
os.chdir("/opt/pumprdr")
import config, db
import services.ton as ton
import services.ton_trading as TT

ME = "EQBuYMVee1RgRir5dwgszWXqzxab89DOXSkcDyCYP-1x9cmp"
MINTS = ["EQCx2uZzAHKztLQkAIhgxchhbpe50qvd2pfGxoZ68I9FaqBq",
         "EQBl5V74_PFE26DMFYAM8mPU8ppo2J7xyR29TzNaXuXfFoHu"]
cfg = config.load()
c = db.connect(cfg.db_path)
row = None
for w in c.execute("SELECT * FROM wallets"):
    if (w["chain"] or "sol") == "ton" and ton.addr_friendly(w["address"]) == ton.addr_friendly(ME):
        row = w
        break
assert row is not None, "wallet"
wid, addr = row["id"], row["address"]
for m in MINTS:
    b = TT.token_balance(addr, m)
    print("bal", m[:8], b, flush=True)
    if b <= 0:
        continue
    for _ in range(3):
        try:
            s = TT.sell_curve(c, cfg, wid, m, b, 800)
            print("sold", m[:8], s.get("out_raw"), flush=True)
            break
        except Exception as e:
            print("err", m[:8], str(e)[:80], flush=True)
            time.sleep(3)
    time.sleep(2)
    print("left", m[:8], TT.token_balance(addr, m), flush=True)
print("TON", round(ton.balance(addr), 4), flush=True)
