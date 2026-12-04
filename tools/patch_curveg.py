import pathlib
P = pathlib.Path("services/engines.py")
s = P.read_text(encoding="utf-8")
old = '''                    try:
                        info = await asyncio.to_thread(TI.fetch, mint)'''
assert s.count(old) == 1, "fetch"
s = s.replace(old, '''                    try:
                        if not await asyncio.to_thread(TT.is_curve, mint):
                            continue
                    except Exception:
                        continue
                    try:
                        info = await asyncio.to_thread(TI.fetch, mint)''')
P.write_text(s, encoding="utf-8")
print("patched gate")
