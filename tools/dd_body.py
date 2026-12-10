#!/usr/bin/env python3
"""Build dedust_swap body per real schema and show current builder source."""
import time
from pytoniq_core import Builder, Address

POOL = Address("0:da138320265af05ff498336a78354c2f425bebc36ebe4c82c295e3702f4424b9")
ME = Address("EQBuYMVee1RgRir5dwgszWXqzxab89DOXSkcDyCYP-1x9cmp")

amount = 20_000_000
limit = 326_676_673_515_563_805_514
deadline = int(time.time()) + 600
qid = int(time.time() * 1000)

sp = Builder()
sp.store_uint(deadline, 32)
sp.store_address(ME)
sp.store_uint(0, 2)
sp.store_bool(False)
sp.store_bool(False)

p = Builder()
p.store_bool(False)
p.store_coins(limit)
p.store_bool(False)

st = Builder()
st.store_address(POOL)
st.store_ref(p.end_cell())

b = Builder()
b.store_uint(0x6F979EF5, 32)
b.store_uint(qid, 64)
b.store_coins(amount)
b.store_ref(st.end_cell())
b.store_ref(sp.end_cell())

c = b.end_cell()
print("bits", len(c.bits), "refs", len(c.refs))
print("boc", c.to_boc().hex())

src = open("services/ton_trading.py").read().splitlines()
start = None
for i, l in enumerate(src):
    if l.startswith("def buy_dedust") or l.startswith("    def buy_dedust"):
        start = i
        break
if start is None:
    print("buy_dedust not found")
else:
    for j in range(start, min(start + 70, len(src))):
        print("%4d %s" % (j + 1, src[j]))
        if j > start and src[j].startswith("def ") or src[j].startswith("async def "):
            break
