import pathlib
p = pathlib.Path("/opt/pumprdr/services/ton.py")
s = p.read_text(encoding="utf-8")
old = '''def jettons(addr: str) -> list:
    d = _get(f"/v2/accounts/{raw(addr)}/jettons", ttl=4)'''
new = '''def jettons(addr: str, limit: int = 100) -> list:
    d = _get(f"/v2/accounts/{raw(addr)}/jettons", {"limit": int(limit)}, ttl=4)'''
assert s.count(old) == 1
p.write_text(s.replace(old, new), encoding="utf-8")
print("ok")
