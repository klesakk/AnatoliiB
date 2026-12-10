import io
p = "services/ton_trading.py"
s = io.open(p, encoding="utf-8").read()
c = 'params={"account": r, "limit": 12, "include_msg_body": "true"},\n'
assert s.count(c) == 1, ("c", s.count(c))
s = s.replace(c, 'params={"account": r, "limit": 8, "include_msg_body": "true"},\n', 1)
d = "            if resp.status_code == 429:\n                time.sleep(1.2 * (_a + 1))\n"
assert s.count(d) == 1, ("d", s.count(d))
s = s.replace(d, "            if resp.status_code == 429:\n                time.sleep(0.4 * (_a + 1))\n", 1)
io.open(p, "w", encoding="utf-8").write(s)

p3 = "tg.py"
s3 = io.open(p3, encoding="utf-8").read()
e = "        with ThreadPoolExecutor(4) as ex:\n            return list(ex.map(one, _part))\n"
assert s3.count(e) == 1, ("e", s3.count(e))
s3 = s3.replace(e, "        with ThreadPoolExecutor(8) as ex:\n            return list(ex.map(one, _part))\n", 1)
io.open(p3, "w", encoding="utf-8").write(s3)
print("ok")
