"""Drop the duplicated warning loop on the danger card and dedupe reasons.

Run: ./.venv/bin/python tools/dupwarn.py
"""
import io

T = "tg.py"
s = io.open(T, encoding="utf-8").read()
old = '''        for w in warns[:4]:
            lines.append(f"• {esc(L(w))}")
        for w in warns[:3]:
            lines.append(f"• {esc(L(w))}")
'''
new = '''        for w in warns[:4]:
            lines.append(f"• {esc(L(w))}")
'''
assert s.count(old) == 1, "loop: %d" % s.count(old)
s = s.replace(old, new)
io.open(T, "w", encoding="utf-8").write(s)

P = "services/tokeninfo.py"
v = io.open(P, encoding="utf-8").read()
a = '    if dangers:\n        return "bad", dangers + warns\n'
assert v.count(a) == 1, "verdict: %d" % v.count(a)
v = v.replace(a, '    warns = list(dict.fromkeys(warns))\n    dangers = list(dict.fromkeys(dangers))\n' + a)
io.open(P, "w", encoding="utf-8").write(v)
print("ok")
