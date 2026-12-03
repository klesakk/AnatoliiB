p = "tg.py"
s = open(p, encoding="utf-8").read()
for a in ["<id>", "<mint>", "<sol>", "<адрес>", "<pct>"]:
    s = s.replace(a, "&lt;" + a[1:-1] + "&gt;")
open(p, "w", encoding="utf-8").write(s)
print("ok")
