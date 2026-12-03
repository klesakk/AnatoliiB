#!/usr/bin/env python3
import re, os, sys, glob
ROOT = "/opt/pumprdr"
os.chdir(ROOT); sys.path.insert(0, ROOT)
from services import i18n

STRICT = "--strict" in sys.argv
CYR = re.compile(r"[А-Яа-яЁё][А-Яа-яЁё\-]*")
FILES = ["tg.py"] + [f for f in glob.glob("services/*.py") if not f.endswith("i18n.py")]
errors, warns = [], []


def norm(s):
    s = re.sub(r"\{em\('([^']*)',\s*'([^']*)'\)\}", r"\2", s)
    s = re.sub(r"\{[^{}]*\}", "1", s)
    return s.replace("\\n", "\n")


for f in FILES:
    src = open(f, encoding="utf-8").read()
    raw = re.findall(r'"([^"\n]*[А-Яа-яЁё][^"\n]*)"', src)
    raw += re.findall(r"'([^'\n]*[А-Яа-яЁё][^'\n]*)'", src)
    for s in sorted({norm(x) for x in raw if len(x.strip()) > 1}):
        if s.lower().strip() in i18n._EXTRA:
            continue
        miss = [w for w in CYR.findall(s) if w.lower() not in i18n._EXTRA]
        if miss:
            errors.append((f, s, miss[:4]))
        else:
            warns.append((f, s))

print(f"warn: {len(warns)} (нет цельного ключа, но все слова переведены)")
if errors:
    print(f"\nFAIL: {len(errors)} строк с непереведёнными словами")
    for f, s, miss in errors[:40]:
        print(f"   [{f}] {'/'.join(miss)} :: {s.replace(chr(10), chr(92) + 'n')[:100]}")
    if len(errors) > 40:
        print(f"   ... ещё {len(errors) - 40}")
    sys.exit(1)
if STRICT and warns:
    print("\nFAIL: --strict")
    sys.exit(1)
print("OK")
