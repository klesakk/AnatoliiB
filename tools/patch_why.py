from pathlib import Path
p = Path("services/exits_loop.py")
s = p.read_text(encoding="utf-8")
a = 'why = "trail" if why_trail else _why(int(r["spent_lamports"] or 0), gross, sl, tp)'
b = 'why = "trail" if why_trail else _why(int(r["spent_lamports"] or 0), net, sl, tp)'
assert s.count(a) == 1, s.count(a)
p.write_text(s.replace(a, b), encoding="utf-8")
print("written")
