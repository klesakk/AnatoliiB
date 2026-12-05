from pathlib import Path
p = Path("services/chart.py")
s = p.read_text(encoding="utf-8")

def sub(a, b, name):
    global s
    assert s.count(a) == 1, (name, s.count(a))
    s = s.replace(a, b)

sub("    _few = _sparse or _flat", "    _few = _flat or len(cs) < 2", "few cond")

sub('''        else:
            bw = max(3, min(13, int(step * 0.7)))''',
'''        else:
            if _sparse:
                d.text((x0 + 12, y0 + 12), "мало данных · свечи собираются",
                       font=_f(16), fill=soft)
            bw = max(3, min(13, int(step * 0.7)))''', "sparse note")

sub('''        d = time.time() - _GL_AT
        if d < 1.2:
            time.sleep(1.2 - d)''',
'''        d = time.time() - _GL_AT
        if d < 2.5:
            time.sleep(2.5 - d)''', "gate")
p.write_text(s, encoding="utf-8")
print("written")
