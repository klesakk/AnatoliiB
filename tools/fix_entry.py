"""Пересчёт entry_price у позиций с объёмом. Без --apply ничего не пишет."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import config, db
import services.ton_trading as TT
import services.positions as Pos

cfg = config.load()
APPLY = "--apply" in sys.argv
c = db.connect(cfg.db_path)
rows = c.execute(
    "SELECT id, mint, amount_raw, spent_lamports, token_decimals, entry_price"
    " FROM positions WHERE CAST(amount_raw AS INTEGER) > 0 ORDER BY id"
).fetchall()
print("к проверке:", len(rows))
bad = same = fixed = 0
for r in rows:
    dec = r["token_decimals"]
    if dec is None:
        try:
            dec = int(TT.token_meta(r["mint"]).get("decimals") or 9)
        except Exception:
            dec = 9
    ep = Pos.entry_price(r["spent_lamports"], r["amount_raw"], dec)
    if ep is None:
        bad += 1
        print(f"#{r['id']} нет данных: amount_raw={r['amount_raw']!r} spent={r['spent_lamports']!r}")
        continue
    old = float(r["entry_price"] or 0)
    if old and abs(old - ep) <= ep * 1e-9:
        same += 1
        print(f"#{r['id']} без изменений {ep:.12g} (dec={dec})")
        continue
    fixed += 1
    print(f"#{r['id']} {r['entry_price']!r} -> {ep:.12g} (dec={dec})")
    if APPLY:
        c.execute("UPDATE positions SET entry_price = ?, token_decimals = ?,"
                  " peak_price = NULL WHERE id = ?", (ep, dec, r["id"]))
if APPLY:
    c.commit()
print(f"к правке: {fixed} · без изменений: {same} · без данных: {bad}"
      f" · режим: {'запись' if APPLY else 'сухой прогон'}")
c.close()
