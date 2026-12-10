import io
p = "tg.py"
s = io.open(p, encoding="utf-8").read()
a = '            f"фильтр ликвидности: <b>≥ ${c[\'min_liq\']}</b>\\n"\n'
assert s.count(a) == 1, ("a", s.count(a))
b = (a + '            f"налог на выход: <b>{\'без налога\' if c[\'max_tax\'] == 0 else (\'любой\' if c[\'max_tax\'] < 0 else \'≤ \' + str(c[\'max_tax\'] // 100) + \'%\')}</b>\\n"\n')
s = s.replace(a, b, 1)
c = '''            [Btn("≥ $300", "snipe:liq:300", "coin"),
             Btn("≥ $1K", "snipe:liq:1000", "coin"),
             Btn("≥ $3K", "snipe:liq:3000", "coin")],
'''
assert s.count(c) == 1, ("c", s.count(c))
d = c + '''            [Btn("налог 0%", "snipe:tax:0", "bolt", "success" if c["max_tax"] == 0 else "primary"),
             Btn("≤ 5%", "snipe:tax:500", "bolt", "success" if c["max_tax"] == 500 else "primary"),
             Btn("любой", "snipe:tax:-1", "bolt", "success" if c["max_tax"] < 0 else "primary")],
'''
s = s.replace(c, d, 1)
e = '''        rows.append([Btn("0.5", "snipe:amt:500000000", "coin"),
                     Btn("1", "snipe:amt:1000000000", "coin"),
                     Btn("2", "snipe:amt:2000000000", "coin")])
'''
assert s.count(e) == 1, ("e", s.count(e))
f = '''        rows.append([Btn("0.005", "snipe:amt:5000000", "coin"),
                     Btn("0.01", "snipe:amt:10000000", "coin"),
                     Btn("0.05", "snipe:amt:50000000", "coin")])
'''
s = s.replace(e, f, 1)
g = "<i>Налога нет — контракт берёт только газ: 0.05 TON на покупку и 0.06 TON на продажу. </i>"
assert s.count(g) == 1, ("g", s.count(g))
h = "<i>Токены с налогом на выход отсекаются фильтром — берём только контракты без побора. Контракт берёт лишь газ: 0.05 TON на покупку и 0.06 TON на продажу. </i>"
s = s.replace(g, h, 1)
io.open(p, "w", encoding="utf-8").write(s)
print("ok")
