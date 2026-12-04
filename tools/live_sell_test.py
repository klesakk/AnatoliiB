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
    if (w["chain"] or "sol") != "ton":
        continue
    if ton.addr_friendly(w["address"]) == ton.addr_friendly(ME):
        row = w
        break
assert row is not None, "кошелёк не найден"
wid = row["id"]

bal = ton.balance(row["address"])
print("баланс до:", round(bal, 4), flush=True)
assert bal >= 0.25, "мало TON, нужно 0.25+"

assert TT.is_curve(MINT), "токен не на кривой"
q0 = TT.quote_sell_curve(MINT, 1_000_000_000, 200)
print("резервы ок, котировка живая", flush=True)

print("покупаем 0.01", flush=True)
r = TT.buy_curve(c, cfg, wid, MINT, 10_000_000, 500)
print("buy:", r.get("hash"), "получено:", r.get("filled"), flush=True)
time.sleep(6)

have = TT.token_balance(row["address"], MINT)
print("жетонов на кошельке:", have, flush=True)
assert have > 0, "жетоны не пришли"

ten = max(1, have // 10)
q = TT.quote_sell_curve(MINT, ten, 200)
print("котировка 10%:", q, flush=True)
print("баланс TON:", round(ton.balance(row["address"]), 4), "нужно value:", q["value"], flush=True)

print("продаём 10%", flush=True)
s = TT.sell_pct(c, cfg, wid, MINT, 10)
print("SELL:", s, flush=True)
time.sleep(6)
print("жетонов после:", TT.token_balance(row["address"], MINT), flush=True)
print("баланс после:", round(ton.balance(row["address"]), 4), flush=True)
