import io
p = "services/tokeninfo.py"
s = io.open(p, encoding="utf-8").read()
a = '''def trending(limit: int = 5) -> list:
    rows = sorted(_assets(), key=lambda x: -x["liq"])[:limit]
'''
assert s.count(a) == 1, ("a", s.count(a))
s = s.replace(a, '''def trending(limit: int = 5) -> list:
    rows = sorted(_assets_bg() or _assets(), key=lambda x: -x["liq"])[:limit]
''', 1)
io.open(p, "w", encoding="utf-8").write(s)
print("ok")
