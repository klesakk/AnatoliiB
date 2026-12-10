t = "/opt/pumprdr/tg.py"
s = open(t).read()
a = 'asyncio.to_thread(CH.resolve, mint, "ton"), 2.5)'
print("resolve", s.count(a))
s = s.replace(a, 'asyncio.to_thread(CH.resolve, mint, "ton"), 1.8)')
a = 'asyncio.to_thread(CH.candles, pool, _alt, 90, "ton"), 2.0)'
print("alt", s.count(a))
s = s.replace(a, 'asyncio.to_thread(CH.candles, pool, _alt, 90, "ton"), 1.5)')
a = 'asyncio.to_thread(CH.candles, _p2, tf, 90, "ton"), 3.0)'
print("p2", s.count(a))
s = s.replace(a, 'asyncio.to_thread(CH.candles, _p2, tf, 90, "ton"), 2.2)')
open(t, "w").write(s)
print("patched")
