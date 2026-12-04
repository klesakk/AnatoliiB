import pathlib
P = pathlib.Path("tg.py")
s = P.read_text(encoding="utf-8")
old = '''def chart_caption(m) -> str:
    dist = ((m["px"] - m["entry"]) / m["entry"] * 100) if m["entry"] else 0.0'''
assert s.count(old) == 1, "dist"
s = s.replace(old, '''def chart_caption(m) -> str:
    _has = bool(m["entry"] and m["px"])
    dist = ((m["px"] - m["entry"]) / m["entry"] * 100) if _has else 0.0''')
old = '''            "<code>вход     $%s\\nцена     $%s\\nот входа %+.1f%%</code>\\n"'''
assert s.count(old) == 1, "fmt"
s = s.replace(old, '''            "<code>вход     $%s\\nцена     $%s\\nот входа %s</code>\\n"''')
old = '''                m["sym"], m["pnl"], DIV, money, CH._pxf(m["entry"]), CH._pxf(m["px"]),
                dist,'''
assert s.count(old) == 1, "args"
s = s.replace(old, '''                m["sym"], m["pnl"], DIV, money, CH._pxf(m["entry"]), CH._pxf(m["px"]),
                ("%+.1f%%" % dist) if _has else "—",''')
P.write_text(s, encoding="utf-8")
print("patched caption")
