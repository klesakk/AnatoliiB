import pathlib
p = pathlib.Path("services/ton_trading.py"); s = p.read_text(encoding="utf-8")
a = '''    return {"name": md.get("name") or "", "symbol": md.get("symbol") or "",
            "image": md.get("image") or "", "decimals": int(md.get("decimals") or 9),
            "holders": int(d.get("holders_count") or 0)}'''
assert s.count(a) == 1
s = s.replace(a, '''    h = int(d.get("holders_count") or 0)
    if not h:
        try:
            hd = ton._get(f"/v2/jettons/{ton.raw(mint)}/holders",
                          {"limit": 1, "offset": 0}, ttl=120) or {}
            h = int(hd.get("total") or 0)
        except Exception:
            h = 0
    return {"name": md.get("name") or "", "symbol": md.get("symbol") or "",
            "image": md.get("image") or "", "decimals": int(md.get("decimals") or 9),
            "holders": h}''', 1)
p.write_text(s, encoding="utf-8")
print("holders source ok")
