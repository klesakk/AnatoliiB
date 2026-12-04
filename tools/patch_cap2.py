import pathlib, json

P = pathlib.Path("services/engines.py")
s = P.read_text(encoding="utf-8")
old = '''                            if await asyncio.to_thread(_open_count, cfg, uid) >= MAX_OPEN:
                                continue'''
assert s.count(old) == 1, "cap"
s = s.replace(old, '''                            _cap = int(u.get("max_open") or 0)
                            if _cap and await asyncio.to_thread(_open_count, cfg, uid) >= _cap:
                                continue''')
P.write_text(s, encoding="utf-8")

T = pathlib.Path("tg.py")
s = T.read_text(encoding="utf-8")
old = '''    return {"on": bool(d.get("on")), "min_liq": int(d.get("min_liq", 300)),
            "amount": int(d.get("amount", 10_000_000))}'''
assert s.count(old) == 1, "snipe_cfg"
s = s.replace(old, '''    return {"on": bool(d.get("on")), "min_liq": int(d.get("min_liq", 300)),
            "amount": int(d.get("amount", 10_000_000)),
            "max_open": int(d.get("max_open", 0))}''')
T.write_text(s, encoding="utf-8")

F = pathlib.Path("data/snipe.json")
d = json.loads(F.read_text(encoding="utf-8"))
for v in d.values():
    v.setdefault("max_open", 0)
F.write_text(json.dumps(d, indent=1, ensure_ascii=False), encoding="utf-8")
print("patched")
