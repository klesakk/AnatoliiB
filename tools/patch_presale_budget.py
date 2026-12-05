import pathlib

P = pathlib.Path("services/engines.py")
s = P.read_text(encoding="utf-8")

old = '''    out = []
    for e in evs:'''
assert s.count(old) == 1, "loop head"
s = s.replace(old, '''    out = []
    budget = 3
    for e in evs:''')

old = '''            m = await asyncio.to_thread(_mint_by_presale, dst.get("address") or "", addr)
            if m:
                out.append(m)'''
assert s.count(old) == 1, "presale call"
s = s.replace(old, '''            if budget <= 0:
                continue
            budget -= 1
            m = await asyncio.to_thread(_mint_by_presale, dst.get("address") or "", addr)
            if m:
                out.append(m)''')

P.write_text(s, encoding="utf-8")
print("patched budget")
