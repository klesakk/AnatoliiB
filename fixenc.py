p = "tg.py"
s = open(p, encoding="utf-8").read()
try:
    fixed = s.encode("cp1251").decode("utf-8")
    open(p, "w", encoding="utf-8").write(fixed)
    print("fixed")
except Exception as e:
    print("no:", e)
