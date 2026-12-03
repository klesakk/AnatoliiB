import db
c = db.connect("data/bot.db")
c.execute("ALTER TABLE clients ADD COLUMN telegram_id INTEGER")
c.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_clients_tg ON clients(telegram_id)")
c.commit()
print("ok")
