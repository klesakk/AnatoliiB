p = "services/chart.py"
s = open(p).read()
old = '''    d.text((56, base), "вход", font=_f(18), fill=soft)
    d.text((56, base + 26), "%.6f %s" % (spent, unit), font=_f(28, True), fill=white)
    d.text((56, base + 68), "сейчас", font=_f(18), fill=soft)
    _sv = "%.6f %s" % (_wv, unit)
    d.text((56, base + 94), _sv, font=_f(28, True), fill=white)
    if tokens:
        d.text((56 + d.textlength(_sv, font=_f(28, True)) + 14, base + 102),
               "%s шт" % _num(tokens), font=_f(19), fill=soft)
    d.text((56, base + 134), "цена %s %s" % (_px(price_px), unit),
           font=_f(17), fill=(118, 130, 146))'''
assert s.count(old) == 1
new = '''    d.text((56, base), "вход", font=_f(18), fill=soft)
    d.text((56, base + 26), "%s %s" % (_px(entry_px), unit),
           font=_f(28, True), fill=white)
    d.text((56, base + 68), "сейчас", font=_f(18), fill=soft)
    d.text((56, base + 94), "%s %s" % (_px(price_px), unit),
           font=_f(28, True), fill=white)
    _sv = "%.6f %s" % (_wv, unit)
    _tl = (" · %s шт" % _num(tokens)) if tokens else ""
    d.text((56, base + 134), ("позиция %s" % _sv) + _tl,
           font=_f(17), fill=(118, 130, 146))'''
s = s.replace(old, new)
open(p, "w").write(s)
print("patched")
