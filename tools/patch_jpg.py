import pathlib
P = pathlib.Path("services/chart.py")
s = P.read_text(encoding="utf-8")
old = '''"pos_%s_%d.png" % ((sym or "x").replace("/", "_"), int(time.time() * 1000))'''
assert s.count(old) == 1, "pos"
s = s.replace(old, '''"pos_%s_%d.jpg" % ((sym or "x").replace("/", "_"), int(time.time() * 1000))''')
old = '''"pc_%s_%d.png" % ((sym or "x").replace("/", "_"), int(time.time() * 1000))'''
assert s.count(old) == 1, "chart"
s = s.replace(old, '''"pc_%s_%d.jpg" % ((sym or "x").replace("/", "_"), int(time.time() * 1000))''')
P.write_text(s, encoding="utf-8")
print("jpg ok")
