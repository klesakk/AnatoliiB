p = "tg.py"
s = open(p, encoding="utf-8").read()
if "пришли" not in s:
    try:
        s = s.encode("cp1251").decode("utf-8")
        print("кодировка исправлена")
    except Exception as e:
        print("кодировку не починить:", e)
if '@dp.message(Imp.phrase)' in s:
    s = s.replace('@dp.message(Imp.phrase)', '@dp.message(Imp.phrase, ~F.text.startswith("/"))')
    print("декоратор поправлен")
open(p, "w", encoding="utf-8").write(s)
