import io
p = "services/chart.py"
s = io.open(p, encoding="utf-8").read()
a = '    hit = _DT.get(pool)\n    if hit and time.time() - hit[0] < 90:\n        return hit[1]\n'
assert s.count(a) == 1, ("a", s.count(a))
s = s.replace(a, '    hit = _DT.get(pool)\n    if hit and time.time() - hit[0] < (90 if hit[1] else 12):\n        return hit[1]\n', 1)
b = '''    for pg in range(6):
        try:
            r = requests.get("https://toncenter.com/api/v3/transactions",
                             params={"account": pool, "limit": 100, "offset": pg * 100,
                                     "include_msg_body": "true"}, timeout=12)
        except Exception:
            break
        if r.status_code != 200:
            break
'''
assert s.count(b) == 1, ("b", s.count(b))
c = '''    for pg in range(6):
        r = None
        for _a in range(3):
            try:
                r = requests.get("https://toncenter.com/api/v3/transactions",
                                 params={"account": pool, "limit": 100, "offset": pg * 100,
                                         "include_msg_body": "true"}, timeout=12)
            except Exception:
                time.sleep(0.8)
                continue
            if r.status_code == 429:
                time.sleep(1.2 * (_a + 1))
                continue
            break
        if r is None or r.status_code != 200:
            break
'''
s = s.replace(b, c, 1)
io.open(p, "w", encoding="utf-8").write(s)
print("ok")
