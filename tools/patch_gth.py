from pathlib import Path
p = Path("services/tokeninfo.py")
s = p.read_text(encoding="utf-8")
a = 'GTH = {"Accept": "application/json;version=20230302"}'
b = 'GTH = {"Accept": "application/json"}'
assert s.count(a) == 1, s.count(a)
p.write_text(s.replace(a, b), encoding="utf-8")
print("patched")
