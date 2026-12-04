import pathlib
P = pathlib.Path("services/engines.py")
s = P.read_text(encoding="utf-8")
old = '''            out.append({"mint": mint, "liq": 0.0, "dex": "stonks-pump"})'''
assert s.count(old) == 1, "append"
s = s.replace(old, '''            out.append({"mint": mint, "liq": 0.0, "dex": "stonks-pump",
                        "born": int(t.get("now") or 0)})''')
old = '''                    born = seen.get(mint)
                    if born and now - born > 2700:
                        continue
                    seen[mint] = born or now'''
assert s.count(old) == 1, "born"
s = s.replace(old, '''                    born = seen.get(mint) or p.get("born") or now
                    if now - born > 2700:
                        continue
                    seen[mint] = born''')
P.write_text(s, encoding="utf-8")
print("patched born")
