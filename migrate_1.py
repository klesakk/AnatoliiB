import db
c = db.connect("data/bot.db")
cols = [r["name"] for r in c.execute("PRAGMA table_info(positions)")]
if "spent_lamports" not in cols:
    c.execute("ALTER TABLE positions ADD COLUMN spent_lamports INTEGER NOT NULL DEFAULT 0")
    c.commit()
print("ok")
