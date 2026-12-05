import pathlib
p = pathlib.Path("/opt/pumprdr/tg.py")
s = p.read_text(encoding="utf-8")
old = '''    if "spent_start" not in pcols:
        c.execute("ALTER TABLE positions ADD COLUMN spent_start TEXT")
        c.execute("UPDATE positions SET spent_start = spent_lamports WHERE spent_start IS NULL")
        c.execute("UPDATE positions SET closed_at = opened_at WHERE status = 'closed'"
                  " AND closed_at IS NULL")
        c.execute("UPDATE positions SET pnl_lamports = -spent_lamports WHERE status = 'closed'"
                  " AND pnl_lamports IS NULL")'''
new = '''    if "spent_start" not in pcols:
        c.execute("ALTER TABLE positions ADD COLUMN spent_start TEXT")
        c.execute("UPDATE positions SET spent_start = spent_lamports WHERE spent_start IS NULL")
    c.execute("UPDATE positions SET closed_at = opened_at WHERE status = 'closed'"
              " AND closed_at IS NULL")
    c.execute("UPDATE positions SET pnl_lamports = -spent_lamports WHERE status = 'closed'"
              " AND pnl_lamports IS NULL")'''
assert s.count(old) == 1
p.write_text(s.replace(old, new), encoding="utf-8")
print("ok")
