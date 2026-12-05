from pathlib import Path
p = Path("services/tokeninfo.py")
s = p.read_text(encoding="utf-8")
a = '''            bid = ((rel.get("base_token") or {}).get("data") or {}).get("id") or ""
            mint = bid.split("_", 1)[1] if "_" in bid else ""'''
b = '''            bid = ((rel.get("base_token") or {}).get("data") or {}).get("id") or ""
            if not bid:
                bid = it.get("id") or ""
            mint = bid.split("_", 1)[1] if "_" in bid else ""'''
assert s.count(a) == 1, s.count(a)
p.write_text(s.replace(a, b), encoding="utf-8")
print("written")
