import db
c = db.connect("data/bot.db")
c.execute("DELETE FROM wallets WHERE id = 2")
c.commit()
print([r["id"] for r in c.execute("SELECT id FROM wallets")])
