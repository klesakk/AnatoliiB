import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import db, config
import services.engines as E
import services.limits as L

cfg = config.load()
c = db.connect(cfg.db_path)
cl = c.execute("SELECT * FROM clients WHERE telegram_id = 1102548374").fetchone()
w = E._first_ton(c, cl["id"])
print("wallet", w["address"])
bal = E._bal_cached(w["id"], w["address"])
res = min(E.RESERVE, bal // 4)
print("bal", bal, "res", res, "max_pos", E._max_pos(c, cl["id"]))
for p in (3, 10, 25, 50):
    print("pct", p, "->", int(max(0, bal - res) * p / 100))
print("daily used", L.daily_volume(c, cl["id"]), "limit", L.daily_limit(c, cl["id"]))
print("sl/tp", L.stop_loss(c, cl["id"]), L.take_profit(c, cl["id"]))
c.close()
