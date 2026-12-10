p = "/opt/pumprdr/tg.py"
s = open(p).read()
old = '''                CH.exit_png, pct, res_pct,
                spent_total / LAMPORTS, out_total, unit_of(chain_of(uid)), _sym, sig, _name, _img)'''
assert s.count(old) == 1
s = s.replace(old, '''                CH.exit_png, pct, res_pct,
                spent_total / LAMPORTS, out_total, unit_of(chain_of(uid)), _sym, sig, _name, _img,
                float(_mb[1].get("entry_ton") or 0.0) if _mb else 0.0,
                float(_mb[1].get("px_ton") or 0.0) if _mb else 0.0)''')
open(p, "w").write(s)
print("call patched")
