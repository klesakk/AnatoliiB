import pathlib

P = pathlib.Path("services/ton.py")
s = P.read_text(encoding="utf-8")
block = '''            if r.status_code == 400 and "duplicate" in r.text.lower():
                import hashlib
                return base64.urlsafe_b64encode(
                    hashlib.sha256(boc).digest()).decode().rstrip("=")
'''
assert s.count(block) == 2, "duplicate block count %d" % s.count(block)
s = s.replace(block + block, block)
P.write_text(s, encoding="utf-8")
print("deduped")
