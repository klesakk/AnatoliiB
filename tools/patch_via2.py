from pathlib import Path

p = Path("services/tokeninfo.py")
s = p.read_text(encoding="utf-8")

a = '                "icon": _icon(mint),\n'
assert s.count(a) == 1, s.count(a)
s = s.replace(a, '                "icon": "",\n', 1)

b = '''    rows.sort(key=lambda x: (_rank(x, q), -x["liq"]))
    return rows[:limit]'''
c = '''    rows.sort(key=lambda x: (_rank(x, q), -x["liq"]))
    try:
        from concurrent.futures import ThreadPoolExecutor
        with ThreadPoolExecutor(6) as ex:
            _ics = list(ex.map(lambda x: _icon(x["mint"]), rows))
        for x, _ic in zip(rows, _ics):
            x["icon"] = _ic
    except Exception:
        pass
    return rows[:limit]'''
assert s.count(b) == 2, s.count(b)
s = s.replace(b, c)
p.write_text(s, encoding="utf-8")

p2 = Path("tg.py")
t = p2.read_text(encoding="utf-8")
d = '''f"\U0001f4b0 <b>${TI.price(r['price'])}</b>\\n"'''
e = '''f"\U0001f4b0 <b>${TI.price(r['price'])}</b>\\n<code>{r['mint']}</code>\\n"'''
assert t.count(d) == 1, t.count(d)
p2.write_text(t.replace(d, e), encoding="utf-8")
print("written")
