import pathlib
p = pathlib.Path("/opt/pumprdr/tg.py")
s = p.read_text(encoding="utf-8")
a = '        c.execute("UPDATE positions SET spent_start = spent_lamports WHERE spent_start IS NULL")\n'
assert s.count(a) == 1
add = ('        c.execute("UPDATE positions SET closed_at = opened_at WHERE status = \'closed\'"\n'
       '                  " AND closed_at IS NULL")\n'
       '        c.execute("UPDATE positions SET pnl_lamports = -spent_lamports WHERE status = \'closed\'"\n'
       '                  " AND pnl_lamports IS NULL")\n')
p.write_text(s.replace(a, a + add), encoding="utf-8")
print("ok")
