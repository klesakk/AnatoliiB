import pathlib
p = pathlib.Path("tg.py"); s = p.read_text(encoding="utf-8")
a = '           "px_ton": _pt0 or ((px / usd) if (usd and px) else 0.0),'
b = ('           "px_ton": ((gross / tok) if (gross > 0 and tok)\n'
     '                      else (_pt0 or ((px / usd) if (usd and px) else 0.0))),')
assert s.count(a) == 1, s.count(a)
p.write_text(s.replace(a, b, 1), encoding="utf-8")
print("ok")
