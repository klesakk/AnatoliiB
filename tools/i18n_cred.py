"""Ensure зачисления is fully translated, without duplicating the key."""
import re
from pathlib import Path

W = "зачисления"
p = Path("services/i18n.py")
s = p.read_text(encoding="utf-8")

L = {"en": "credit", "zh": "到账", "es": "acreditación", "tr": "alacak"}
pat = re.compile('"%s":\\s*\\{([^}]*)\\}' % W)
m = pat.search(s)

if m:
    print("existing:", m.group(0))
    body = m.group(1)
    miss = {k: v for k, v in L.items() if '"%s"' % k not in body}
    print("missing langs:", list(miss))
    if miss:
        nb = body.rstrip().rstrip(",") + ", " + ", ".join(
            '"%s": "%s"' % (k, v) for k, v in miss.items())
        s = s[:m.start(1)] + nb + s[m.end(1):]
        compile(s, "i18n.py", "exec")
        p.write_text(s, encoding="utf-8")
        print("EXTENDED")
    else:
        print("complete already")
else:
    a = ('_EXTRA_PAT = re.compile("|".join('
         '_p if isinstance(_p, str) else _p.pattern for _, _p in _B), re.I)')
    assert s.rstrip().endswith(a), "unexpected tail: %r" % s.rstrip()[-90:]
    s = s.rstrip("\n") + "\n" + (
        '\n_EXTRA.update({"%s": {"en": "credit", "zh": "到账", '
        '"es": "acreditación", "tr": "alacak"}})\n'
        '_B.append(("%s", re.escape("%s")))\n' % (W, W, W) + a + "\n")
    compile(s, "i18n.py", "exec")
    p.write_text(s, encoding="utf-8")
    print("APPENDED")
