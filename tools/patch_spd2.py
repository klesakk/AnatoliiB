from pathlib import Path
p = Path("services/tokeninfo.py")
s = p.read_text(encoding="utf-8")
a = '''    for i in range(3):
        try:
            r = requests.get(GT_SEARCH.format(quote(q), net), headers=GTH, timeout=3)
            if r.status_code == 429:
                time.sleep(0.7 * (i + 1))
                continue'''
b = '''    for i in range(2):
        try:
            r = requests.get(GT_SEARCH.format(quote(q), net), headers=GTH, timeout=3)
            if r.status_code == 429:
                time.sleep(0.35 * (i + 1))
                continue'''
assert s.count(a) == 1, s.count(a)
p.write_text(s.replace(a, b), encoding="utf-8")

p2 = Path("tg.py")
t = p2.read_text(encoding="utf-8")
c = 'rows = await asyncio.to_thread(TI.search, text, 8, "")'
d = 'rows = await asyncio.to_thread(TI.search, text, 8, chain_of(q.from_user.id))'
assert t.count(c) == 1, t.count(c)
p2.write_text(t.replace(c, d), encoding="utf-8")
print("written")
