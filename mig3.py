import db
c = db.connect("data/bot.db")
cols = [r["name"] for r in c.execute("PRAGMA table_info(limits)")]
if "stop_loss_pct" not in cols:
    c.execute("ALTER TABLE limits ADD COLUMN stop_loss_pct REAL NOT NULL DEFAULT 25")
if "take_profit_pct" not in cols:
    c.execute("ALTER TABLE limits ADD COLUMN take_profit_pct REAL NOT NULL DEFAULT 50")
c.commit()
print("ok")
