import io
p = "services/tokeninfo.py"
s = io.open(p, encoding="utf-8").read()
a = '''        r = requests.get(f"{TONA}/v2/rates",
                         params={"tokens": addr, "currencies": "usd"}, timeout=5)
'''
assert s.count(a) == 1, ("a", s.count(a))
s = s.replace(a, '''        r = requests.get(f"{TONA}/v2/rates",
                         params={"tokens": addr, "currencies": "usd"}, timeout=4,
                         headers=ton._hdr())
''', 1)
io.open(p, "w", encoding="utf-8").write(s)
print("ok")
