import sys, os
sys.path.insert(0, "/opt/pumprdr")
os.chdir("/opt/pumprdr")
import config, db
cfg = config.load()
c = db.connect(cfg.db_path)
r = c.execute("select pnl_lamports from positions where id = 67").fetchone()
if r and int(r[0] or 0) == -30000000:
    c.execute("UPDATE positions SET pnl_lamports = -11011000 WHERE id = 67")
    c.commit()
    print("fixed 67")
else:
    print("skip", r[0] if r else None)
