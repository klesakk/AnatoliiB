import pathlib
c = pathlib.Path("services/chart.py"); s = c.read_text(encoding="utf-8")
a = "and os.path.getsize(os.path.join(d, f)) > 120_000)"
assert s.count(a) == 1
c.write_text(s.replace(a, "and os.path.getsize(os.path.join(d, f)) > 60_000)", 1), encoding="utf-8")
print("filter ok")
