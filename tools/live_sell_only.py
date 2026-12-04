import time
import config, db
import services.ton as ton
import services.ton_trading as TT

MINT = "EQB04W43Pm9_prmmLOqtPkinv82CYzPADOFqc8E0eNOrmCmt"
ME = "EQBuYMVee1RgRir5dwgszWXqzxab89DOXSkcDyCYP-1x9cmp"

cfg = config.load()
c = db.connect(cfg.db_path)
row = None
for w in c.execute("SELECT * FROM wallets"):
    if (w["chain"] or "sol") == "ton" and \
       ton.addr_friendly(w["address"]) == ton.addr_friendly(ME):
        row = w
        break
assert row is not None, "кошелёк не найден"
wid = row["id"]

have = TT.token_balance(row["address"], MINT)
print("жетонов:", have, "TON:", round(ton.balance(row["address"]), 4), flush=True)
ten = max(1, have // 10)
print("котировка:", TT.quote_sell_curve(MINT, ten, 200), flush=True)

s = TT.sell_pct(c, cfg, wid, MINT, 10)
print("SELL:", s, flush=True)
time.sleep(8)
print("жетонов после:", TT.token_balance(row["address"], MINT), flush=True)
print("TON после:", round(ton.balance(row["address"]), 4), flush=True)
