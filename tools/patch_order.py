import pathlib
P = pathlib.Path("services/exits_loop.py")
s = P.read_text(encoding="utf-8")
old = '''            sl, tp = float(r["sl"] or 0), float(r["tp"] or 0)
            if sl <= 0 and tp <= 0:
                continue
'''
assert s.count(old) == 1, "early skip"
s = s.replace(old, '''            sl, tp = float(r["sl"] or 0), float(r["tp"] or 0)
''')
old = '''            why = _why(int(r["spent_lamports"] or 0), gross, sl, tp)'''
assert s.count(old) == 1, "why"
s = s.replace(old, '''            if sl <= 0 and tp <= 0:
                continue
            why = _why(int(r["spent_lamports"] or 0), gross, sl, tp)''')
P.write_text(s, encoding="utf-8")
print("patched order")
