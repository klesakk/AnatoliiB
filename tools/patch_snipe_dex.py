import pathlib
p = pathlib.Path("/opt/pumprdr/services/engines.py")
s = p.read_text(encoding="utf-8")
old = '''                    try:
                        await asyncio.to_thread(TT.bonding_data, mint)
                    except Exception:
                        continue
'''
new = '''                    try:
                        await asyncio.to_thread(TT.bonding_data, mint)
                    except Exception:
                        _dx = (p.get("dex") or "")
                        if "ston" not in _dx:
                            continue
'''
assert s.count(old) == 1
p.write_text(s.replace(old, new), encoding="utf-8")
print("ok")
