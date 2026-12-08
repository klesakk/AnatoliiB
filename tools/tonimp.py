import io
p = "services/tokeninfo.py"
s = io.open(p, encoding="utf-8").read()
if "from services import ton" not in s:
    a = "from urllib.parse import quote\n"
    assert s.count(a) == 1, ("a", s.count(a))
    s = s.replace(a, a + "from services import ton\n", 1)
    io.open(p, "w", encoding="utf-8").write(s)
print("ok")
