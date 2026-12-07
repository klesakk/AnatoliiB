import db
c = db.connect("data/bot.db")
for r in c.execute("SELECT id, wallet_id, substr(mint,1,12), amount_raw, spent_lamports FROM positions WHERE status='open' ORDER BY id"):
    print(tuple(r))
