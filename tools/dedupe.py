"""Merge duplicate open positions for the same wallet and mint.

Run with PYTHONPATH=. :  PYTHONPATH=. ./.venv/bin/python tools/dedupe.py
"""

import db
c = db.connect("data/bot.db")
before = c.execute("SELECT COUNT(*) FROM positions WHERE status='open'").fetchone()[0]
rows = c.execute(
    "SELECT wallet_id, mint, GROUP_CONCAT(id) g, COUNT(*) n FROM positions"
    " WHERE status='open' GROUP BY wallet_id, mint HAVING n > 1").fetchall()
for r in rows:
    ids = sorted(int(x) for x in r["g"].split(","))
    keep = ids[0]
    k = c.execute("SELECT token_decimals FROM positions WHERE id=?", (keep,)).fetchone()
    dec = int(k["token_decimals"] or 9)
    amt = sp = 0
    for pid in ids:
        p = c.execute("SELECT amount_raw, spent_lamports FROM positions WHERE id=?", (pid,)).fetchone()
        amt += int(p["amount_raw"] or 0)
        sp += int(p["spent_lamports"] or 0)
    ep = (sp / 1e9) / (amt / 10 ** dec) if amt else None
    c.execute("UPDATE positions SET amount_raw=?, amount_start=?, spent_lamports=?,"
              " spent_start=?, entry_price=?, token_decimals=? WHERE id=?",
              (str(amt), str(amt), sp, sp, ep, dec, keep))
    c.execute("UPDATE positions SET status='merged' WHERE id IN (%s)"
              % ",".join(str(x) for x in ids[1:]))
c.commit()
after = c.execute("SELECT COUNT(*) FROM positions WHERE status='open'").fetchone()[0]
print("groups", len(rows), "open", before, "->", after)
