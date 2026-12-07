import pathlib
p = pathlib.Path("tg.py"); L = p.read_text(encoding="utf-8").split("\n")
def idx(sub):
    hits = [i for i, l in enumerate(L) if sub in l]
    assert len(hits) == 1, (sub, len(hits))
    return hits[0]
i = idx('pool = ex.get("pair") or await asyncio.to_thread(CH.resolve, mint, "ton")')
L[i:i + 1] = [
    '            try:',
    '                pool = ex.get("pair") or await asyncio.wait_for(',
    '                    asyncio.to_thread(CH.resolve, mint, "ton"), 3.0)',
    '            except Exception:',
    '                pool = ex.get("pair") or ""',
]
j = idx('pool, _alt, 90, "ton"), 5.0)')
L[j] = L[j].replace('5.0)', '2.5)')
k = [n for n, l in enumerate(L) if 'CH.candles, pool, tf, 90, "ton"), 6.0)) if pool else []' in l]
assert len(k) == 2, len(k)
for n in k:
    L[n] = L[n].replace('6.0)', '3.0)')
p.write_text("\n".join(L), encoding="utf-8")
print("ok")
