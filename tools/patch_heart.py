from pathlib import Path
p = Path("tg.py")
s = p.read_text(encoding="utf-8")

a1 = '''        body = (f"{em('logo', '\U0001f48e')} <b>{r['symbol']}</b> \u00b7 {esc(r['name'])}\\n"'''
b1 = '''        body = (f"\U0001f49c <b>{r['symbol']}</b> \u00b7 {esc(r['name'])}\\n"'''
assert s.count(a1) == 1, s.count(a1)
s = s.replace(a1, b1)

a2 = '''            title=f"{r['symbol']} ({r['name']})",'''
b2 = '''            title=f"\U0001f49c {r['symbol']} \u00b7 {r['name']}",'''
assert s.count(a2) == 1, s.count(a2)
s = s.replace(a2, b2)

a3 = '''{em('logo', '\U0001f48e')} <b>{esc(r['symbol'])}</b>'''
if s.count(a3) == 1:
    s = s.replace(a3, '''\U0001f49c <b>{esc(r['symbol'])}</b>''')
    print("list too")

p.write_text(s, encoding="utf-8")
print("written")
