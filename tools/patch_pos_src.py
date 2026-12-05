import pathlib

P = pathlib.Path("tg.py")
s = P.read_text(encoding="utf-8")

old = '''           "src": (pos.get("source") or ""),'''
assert s.count(old) == 1, "metrics src"
s = s.replace(old, '''           "src": (pos.get("source") or ""),
           "src_addr": (pos.get("source_addr") or ""),''')

old = '''    cap = (f"{em('diamond','💎')} <b>{'+' if _d >= 0 else '−'}"
           f"{sol_str(abs(_d))} TON</b>\\n")'''
assert s.count(old) == 1, "caption"
s = s.replace(old, '''    cap = (f"{em('diamond','💎')} <b>{'+' if _d >= 0 else '−'}"
           f"{sol_str(abs(_d))} TON</b>\\n")
    if m.get("src") == "копия" and m.get("src_addr"):
        cap += "копия <code>%s</code>\\n" % short(m["src_addr"], 6)''')

P.write_text(s, encoding="utf-8")
print("patched pos src")
