import re

C = "services/chart.py"
T = "tg.py"
s = open(C, encoding="utf-8").read()
t = open(T, encoding="utf-8").read()


def one(buf, a, b, n=1):
    assert buf.count(a) == n, (buf.count(a), a[:60])
    return buf.replace(a, b)


s = one(s, "    if len(data) < 4 and net == \"ton\":", "    if len(data) < 12 and net == \"ton\":")
s = one(s, '_ton_candles(pool, "1", 500, pages=3)', '_ton_candles(pool, "1", 500, pages=4)')

t = one(t, 'asyncio.to_thread(CH.candles, pool, tf, 90, "ton"), 1.5)',
        'asyncio.to_thread(CH.candles, pool, tf, 90, "ton"), 8.0)')
t = one(t, 'asyncio.to_thread(CH.candles, pool, tf, 90, "ton"), 2.5)) if pool else []',
        'asyncio.to_thread(CH.candles, pool, tf, 90, "ton"), 6.0)) if pool else []', 2)

open(C, "w", encoding="utf-8").write(s)
open(T, "w", encoding="utf-8").write(t)
import py_compile
py_compile.compile(C, doraise=True)
py_compile.compile(T, doraise=True)
print("okwait")
