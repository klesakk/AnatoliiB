import sqlite3
from pathlib import Path
import config

cfg = config.load()
cx = sqlite3.connect(cfg.db_path)
cols = [r[1] for r in cx.execute("PRAGMA table_info(positions)")]
if "base_bal" not in cols:
    cx.execute("ALTER TABLE positions ADD COLUMN base_bal INTEGER NOT NULL DEFAULT 0")
    cx.commit()
    print("column added")
else:
    print("column exists")
cx.close()

def sub(path, a, b, name):
    p = Path(path)
    s = p.read_text(encoding="utf-8")
    assert s.count(a) == 1, (name, s.count(a))
    p.write_text(s.replace(a, b), encoding="utf-8")
    print("ok", name)

# 1) snipe insert
sub("services/engines.py",
'''                " spent_lamports, spent_start, status, source, source_addr)"
                " VALUES (?,?,?,?,?,?,'open',?,?)",
                (w["id"], mint, got, got, amt, amt, tag, src))''',
'''                " spent_lamports, spent_start, status, source, source_addr, base_bal)"
                " VALUES (?,?,?,?,?,?,'open',?,?,?)",
                (w["id"], mint, got, got, amt, amt, tag, src, int(base or 0)))''', "eng insert")

# 2) tg fill helper A
sub("tg.py",
'''                          " spent_start = ?, entry_price = ?, token_decimals = ?,"
                          " status = 'open' WHERE id = ?",
                          (have, have, int(lamports), ep, dec, pid))''',
'''                          " spent_start = ?, entry_price = ?, token_decimals = ?,"
                          " base_bal = ?, status = 'open' WHERE id = ?",
                          (have, have, int(lamports), ep, dec, int(base or 0), pid))''', "fill A")

# 3) tg fill helper B
sub("tg.py",
'''                    " entry_price = ?, token_decimals = ?, status = 'open' WHERE id = ?",
                    (got, got, int(lamports), _ep, _dec, _pid))''',
'''                    " entry_price = ?, token_decimals = ?, base_bal = ?,"
                    " status = 'open' WHERE id = ?",
                    (got, got, int(lamports), _ep, _dec, int(_b0 or 0), _pid))''', "fill B")

# 4) limit order fill
sub("tg.py",
'''                if o["side"] == "buy":
                    if och == "ton":
                        _r = TT.buy(c, cfg, o["wallet_id"], o["mint"], int(o["lamports"] or 0), oslip)
                        c.execute(
                            "INSERT INTO positions (wallet_id, mint, amount_raw, amount_start,"
                            " spent_lamports, spent_start, status) VALUES (?,?,?,?,?,?,'open')",
                            (o["wallet_id"], o["mint"], int(_r.get("filled") or _r["out_raw"]),
                             int(_r.get("filled") or _r["out_raw"]), int(o["lamports"] or 0),
                             int(o["lamports"] or 0)))''',
'''                if o["side"] == "buy":
                    if och == "ton":
                        _lb = 0
                        try:
                            _lw = c.execute("SELECT address FROM wallets WHERE id = ?",
                                            (o["wallet_id"],)).fetchone()
                            _lb = TT.token_balance(_lw["address"], o["mint"])
                        except Exception:
                            _lb = 0
                        _r = TT.buy(c, cfg, o["wallet_id"], o["mint"], int(o["lamports"] or 0), oslip)
                        c.execute(
                            "INSERT INTO positions (wallet_id, mint, amount_raw, amount_start,"
                            " spent_lamports, spent_start, status, base_bal)"
                            " VALUES (?,?,?,?,?,?,'open',?)",
                            (o["wallet_id"], o["mint"], int(_r.get("filled") or _r["out_raw"]),
                             int(_r.get("filled") or _r["out_raw"]), int(o["lamports"] or 0),
                             int(o["lamports"] or 0), _lb))''', "limit fill")

# 5) fixamt delta
sub("tg.py",
'''                            r2 = c.execute("SELECT amount_raw FROM positions WHERE id = ?",
                                           (p,)).fetchone()
                            old = int(r2["amount_raw"] or 0) if r2 else 0
                            if old == v:
                                return''',
'''                            r2 = c.execute("SELECT amount_raw, base_bal FROM positions"
                                           " WHERE id = ?", (p,)).fetchone()
                            old = int(r2["amount_raw"] or 0) if r2 else 0
                            v = v - int((r2["base_bal"] if r2 else 0) or 0)
                            if v <= 0 or old == v:
                                return''', "fixamt delta")
