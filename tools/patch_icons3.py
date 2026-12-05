from pathlib import Path
p = Path("services/tokeninfo.py")
s = p.read_text(encoding="utf-8")
a = '_im = {a.get("mint"): a.get("image_url") or "" for a in _assets()}'
b = '_im = {a.get("mint"): a.get("icon") or "" for a in _assets()}'
assert s.count(a) == 1, s.count(a)
p.write_text(s.replace(a, b), encoding="utf-8")
print("written")
