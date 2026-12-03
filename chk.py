import db
print([r["name"] for r in db.connect("data/bot.db").execute("PRAGMA table_info(clients)")])
