import re, pathlib
c = pathlib.Path("services/chart.py"); s = c.read_text(encoding="utf-8")
pat = re.compile(r"    _inf = info or \{\}\n.*?    if POS_CHART and isinstance\(chart, \(list, tuple\)\) and len\(chart\) > 0:", re.S)
assert len(pat.findall(s)) == 1
s = pat.sub("    if isinstance(chart, (list, tuple)) and len(chart) > 0:", s)
s = s.replace("POS_CHART = False", "POS_CHART = True", 1)
a = '''            od.polygon(pts + [(x1, y1), (x0, y1)], fill=acc + (62,))
            od.line(pts, fill=acc + (255,), width=6, joint="curve")'''
assert s.count(a) == 1
s = s.replace(a, '''            od.polygon(pts + [(x1, y1), (x0, y1)], fill=acc + (52,))
            od.line(pts, fill=acc + (70,), width=14, joint="curve")
            od.line(pts, fill=acc + (255,), width=6, joint="curve")''', 1)
c.write_text(s, encoding="utf-8")
print("chart back")
t = pathlib.Path("tg.py"); g = t.read_text(encoding="utf-8")
a1 = '        await render(bot, chat_id, uid, (note + "\\n\\n" if note else "") + text, kb_main(False, chain, 0.0))'
a2 = '    await render(bot, chat_id, uid, "\\n".join(head), kb_main(True, chain, total))'
n = 0
if a1 in g:
    g = g.replace(a1, a1[:-1] + ", photo=True)", 1); n += 1
if a2 in g:
    g = g.replace(a2, a2[:-1] + ", photo=True)", 1); n += 1
t.write_text(g, encoding="utf-8")
print("photo restored:", n)
