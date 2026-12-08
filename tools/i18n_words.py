#!/usr/bin/env python3
"""Гарантировать слова в _EXTRA/_B и пересобрать _EXTRA_PAT. Идемпотентно."""
import json, pathlib, subprocess, sys

P = pathlib.Path("services/i18n.py")
PY = "./.venv/bin/python"
MARK = "# --- i18n: гарантия слов ---"
TR = (("хороший", {"en": "good", "zh": "好", "es": "bueno", "tr": "iyi"}),
      ("пользоваться", {"en": "to use", "zh": "使用", "es": "usar", "tr": "kullanmak"}))

PROBE = (
    "import services.i18n as m, json\n"
    "out={}\n"
    "for w in ('хороший','пользоваться'):\n"
    "    out[w]={'entry':m._EXTRA.get(w),'in_b':any(w==k for k,_ in m._B),"
    "'pat':bool(m._EXTRA_PAT.search(w))}\n"
    "print(json.dumps(out,ensure_ascii=False))\n"
)

def probe():
    r = subprocess.run([PY, "-c", PROBE], capture_output=True, text=True)
    return r.stdout.strip() or ("ERR " + r.stderr.strip()[-500:])

print("до правки:", probe())

src = P.read_text(encoding="utf-8")
if MARK in src:
    print("блок уже вставлен, только перепроверяю")
else:
    block = [
        "", MARK,
        "for _w, _tr in (%r," % (TR[0],),
        "                %r):" % (TR[1],),
        "    _d = _EXTRA.setdefault(_w, {})",
        "    for _k, _v in _tr.items():",
        "        _d.setdefault(_k, _v)",
        "    if not any(_w == _b for _b, _ in _B):",
        "        _B.append((_w, re.compile(re.escape(_w), re.I)))",
        '_EXTRA_PAT = re.compile("|".join(_p if isinstance(_p, str) else _p.pattern for _, _p in _B), re.I)',
    ]
    P.write_text(src.rstrip("\n") + "\n" + "\n".join(block) + "\n", encoding="utf-8")
    print("блок вставлен")

subprocess.run([PY, "-m", "py_compile", "services/i18n.py"], check=True)
after = probe()
print("после правки:", after)
assert "\"in_b\": true" in after and "\"pat\": true" in after, "паттерн не видит слова"
print("ok")
