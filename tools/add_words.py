from pathlib import Path

p = Path("services/i18n.py")
s = p.read_text(encoding="utf-8")
w = "\u043b\u0438\u043c\u0438\u0442\u0435\u0440\u0430"
if w not in s:
    s = s.rstrip() + (
        "\n\nif isinstance(_EXTRA, dict):\n"
        "    _EXTRA[%r] = 1\n"
        "else:\n"
        "    _EXTRA.add(%r)\n" % (w, w))
    p.write_text(s, encoding="utf-8")
    print("added", w)
else:
    print("exists")
