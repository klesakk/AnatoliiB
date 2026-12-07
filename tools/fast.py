import pathlib
p = pathlib.Path("tg.py"); s = p.read_text(encoding="utf-8")
def r(a, b):
    global s
    assert s.count(a) == 1, (a[:45], s.count(a))
    s = s.replace(a, b, 1)
r('BANNER = os.path.join("data", "banner.png")', 'BANNER = os.path.join("data", "banner.jpg")')
r('''        def one(w):
            try:
                if chain == "ton":
                    return ton.balance(w["address"])
                return (solana_client.sol_balance(rpc, w["address"]) or 0) / LAMPORTS
            except Exception:
                return 0.0''',
  '''        def one(w):
            hit = BALCACHE.get(w["address"])
            if hit and time.time() - hit[0] < 20:
                return hit[1]
            try:
                v = (ton.balance(w["address"]) if chain == "ton"
                     else (solana_client.sol_balance(rpc, w["address"]) or 0) / LAMPORTS)
            except Exception:
                v = 0.0
            BALCACHE[w["address"]] = (time.time(), v)
            return v''')
r('    for _tf in ("1", "5", "15", "60", "240", "D"):', '    for _tf in ("5", "15", "60"):')
r('''            for _ in range(20):
                await asyncio.sleep(30)''',
  '''            for _ in range(20):
                await asyncio.sleep(45)''')
p.write_text(s, encoding="utf-8")
print("tg fast ok")
c = pathlib.Path("services/chart.py"); q = c.read_text(encoding="utf-8")
a = '''    path = f"{DIR}/{mint}_{tf}.png"
    img.save(path, "PNG")'''
assert q.count(a) == 1
q = q.replace(a, '''    path = f"{DIR}/{mint}_{tf}.jpg"
    img.save(path, "JPEG", quality=86, optimize=True)''', 1)
c.write_text(q, encoding="utf-8")
print("chart fast ok")
