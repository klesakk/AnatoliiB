import io
p = "services/ton_trading.py"
s = io.open(p, encoding="utf-8").read()
a = '                if s0.remaining_bits >= 32 and s0.load_uint(32) == DEX_BUY:\n'
assert s.count(a) == 1, ("a", s.count(a))
s = s.replace(a, '                if s0.remaining_bits >= 32 and s0.load_uint(32) in (DEX_BUY, DEX_SELL):\n', 1)
b = 'params={"account": r, "limit": 10, "include_msg_body": "true"},\n'
assert s.count(b) == 1, ("b", s.count(b))
s = s.replace(b, 'params={"account": r, "limit": 25, "include_msg_body": "true"},\n', 1)
io.open(p, "w", encoding="utf-8").write(s)
print("ok")
