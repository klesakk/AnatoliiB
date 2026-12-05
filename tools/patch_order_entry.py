import sys, os
sys.path.insert(0, "/opt/pumprdr")
os.chdir("/opt/pumprdr")
from pathlib import Path
import config, db
import services.positions as Pos

p = Path("tg.py")
s = p.read_text(encoding="utf-8")
a = '''                        c.execute(
                            "INSERT INTO positions (wallet_id, mint, amount_raw, amount_start,"
                            " spent_lamports, spent_start, status, base_bal)"
                            " VALUES (?,?,?,?,?,?,'open',?)",
                            (o["wallet_id"], o["mint"], int(_r.get("filled") or _r["out_raw"]),
                             int(_r.get("filled") or _r["out_raw"]), int(o["lamports"] or 0),
                             int(o["lamports"] or 0), _lb))'''
b = '''                        _got = int(_r.get("filled") or _r.get("out_raw") or 0)
                        try:
                            _dec = int(TT.token_meta(o["mint"]).get("decimals") or 9)
                        except Exception:
                            _dec = 9
                        _ep = Pos.entry_price(int(o["lamports"] or 0), _got, _dec)
                        c.execute(
                            "INSERT INTO positions (wallet_id, mint, amount_raw, amount_start,"
                            " spent_lamports, spent_start, status, base_bal, entry_price,"
                            " token_decimals)"
                            " VALUES (?,?,?,?,?,?,'open',?,?,?)",
                            (o["wallet_id"], o["mint"], _got, _got, int(o["lamports"] or 0),
                             int(o["lamports"] or 0), _lb, _ep, _dec))'''
assert s.count(a) == 1, s.count(a)
p.write_text(s.replace(a, b), encoding="utf-8")
print("patched")

cfg = config.load()
c = db.connect(cfg.db_path)
r = c.execute("select id, amount_raw, spent_lamports, token_decimals from positions where id = 71").fetchone()
if r and int(r["amount_raw"] or 0) > 0:
    ep = Pos.entry_price(int(r["spent_lamports"]), int(r["amount_raw"]), int(r["token_decimals"] or 9))
    c.execute("update positions set entry_price = ? where id = 71", (ep,))
    c.commit()
    print("pos71 entry", ep)
