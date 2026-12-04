import config, db
import services.limits as L

cfg = config.load()
c = db.connect(cfg.db_path)
w = c.execute("SELECT id, client_id FROM wallets WHERE address LIKE 'EQBuYMVee%'").fetchone()
assert w, "кошелёк не найден"
amt = 600192419973
cur = c.execute("SELECT id FROM positions WHERE mint = ? AND status = 'open'",
                ("EQB04W43Pm9_prmmLOqtPkinv82CYzPADOFqc8E0eNOrmCmt",)).fetchone()
if cur:
    print("позиция уже есть", cur["id"])
else:
    c.execute("""INSERT INTO positions (wallet_id, mint, amount_raw, amount_start,
                 spent_lamports, spent_start, status)
                 VALUES (?,?,?,?,?,?, 'open')""",
              (w["id"], "EQB04W43Pm9_prmmLOqtPkinv82CYzPADOFqc8E0eNOrmCmt",
               amt, amt, 10_000_000, 10_000_000))
    c.commit()
    print("позиция создана")
L.set_pct(c, w["client_id"], "sl", 15)
L.set_pct(c, w["client_id"], "tp", 0)
print("sl=15 tp=0")
