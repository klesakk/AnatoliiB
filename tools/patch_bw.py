c = "/opt/pumprdr/services/chart.py"
s = open(c).read()
a = "        bw = max(3.0, min(step * 0.72, 40))"
assert s.count(a) == 1
s = s.replace(a, "        bw = max(3.0, min(step * 0.62, 13))")
open(c, "w").write(s)

t = "/opt/pumprdr/tg.py"
s = open(t).read()
for a, b in (('asyncio.to_thread(CH.resolve, mint, "ton"), 2.5)', 'asyncio.to_thread(CH.resolve, mint, "ton"), 1.8)'),
             ('asyncio.to_thread(CH.candles, pool, _alt, 90, "ton"), 2.0)', 'asyncio.to_thread(CH.candles, pool, _alt, 90, "ton"), 1.5)'),
             ('asyncio.to_thread(CH.candles, _p2, tf, 90, "ton"), 3.0)', 'asyncio.to_thread(CH.candles, _p2, tf, 90, "ton"), 2.2)')):
    assert s.count(a) == 1, a
    s = s.replace(a, b)
open(t, "w").write(s)
print("patched")
