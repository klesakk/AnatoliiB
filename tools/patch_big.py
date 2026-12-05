from pathlib import Path
p = Path("services/chart.py")
s = p.read_text(encoding="utf-8")

def sub(a, b, name):
    global s
    assert s.count(a) == 1, (name, s.count(a))
    s = s.replace(a, b)

sub('''        d.text((bx, 76), name, font=_f(9), fill=dim)
        d.text((bx, 87), str(val or "0"), font=_f(14, True), fill=white)''',
'''        d.text((bx, 72), name, font=_f(12), fill=dim)
        d.text((bx, 90), str(val or "0"), font=_f(22, True), fill=white)''', "metrics")

sub('    d.line([(26, 110), (w - 26, 110)], fill=(26, 34, 45))',
    '    d.line([(26, 122), (w - 26, 122)], fill=(26, 34, 45))', "rule")

sub('''        d.text((tx, 124), label, font=fnt, fill=white if key == tf else dim)
        if key == tf:
            d.rounded_rectangle([tx, 145, tx + tw, 147], 1, fill=accent)''',
'''        d.text((tx, 136), label, font=fnt, fill=white if key == tf else dim)
        if key == tf:
            d.rounded_rectangle([tx, 157, tx + tw, 159], 1, fill=accent)''', "tabs")

sub('    top, volh = 166, 62', '    top, volh = 178, 62', "top")

p.write_text(s, encoding="utf-8")
print("written")
