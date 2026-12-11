"""Diagnose the sell-success notification path and tighten payout polling."""
from __future__ import annotations

import difflib
from pathlib import Path

P = Path("tg.py")
src = P.read_text(encoding="utf-8")
lines = src.splitlines()
print(f"tg.py lines: {len(lines)}")

KEYS = ("Продано", "продано", "Зачислено", "зачислено", "зачисл")
hits = [i for i, ln in enumerate(lines, 1) if any(k in ln for k in KEYS)]
print("hits:", hits[:40], "total", len(hits))
if not hits:
    raise SystemExit("no keyword hits")

first = hits[0]


def fn_bounds(idx: int) -> tuple[int, int]:
    top = 1
    for n in range(idx, 0, -1):
        s = lines[n - 1]
        if s[:1] not in (" ", "\t") and s.lstrip().startswith(("async def ", "def ")):
            top = n
            break
    bot = len(lines)
    for n in range(idx + 1, len(lines) + 1):
        s = lines[n - 1]
        if s[:1] not in (" ", "\t") and s.lstrip().startswith(("async def ", "def ", "class ")):
            bot = n - 1
            break
    return top, bot


top, bot = fn_bounds(first)
print(f"function bounds: {top}-{bot}")
print(f"function head: {lines[top - 1]}")

for h in hits[:6]:
    lo, hi = max(1, h - 12), min(len(lines), h + 12)
    print(f"\n----- around {h} -----")
    for n in range(lo, hi + 1):
        print(f"{'>>' if n == h else '  '}{n:5d} {lines[n - 1]}")

body = lines[top - 1:bot]
print("\n----- sleeps / ranges / utime in function -----")
for off, ln in enumerate(body, top):
    if "sleep" in ln or "range(" in ln or "utime" in ln or "while " in ln:
        print(f"{off:5d} {ln}")

old_body = "\n".join(body)
new_body = old_body
n = 0
for a, b in (("sleep(0.7)", "sleep(0.3)"), ("sleep(0.8)", "sleep(0.3)"),
             ("sleep(1.0)", "sleep(0.3)"), ("sleep(1.2)", "sleep(0.3)")):
    c = new_body.count(a)
    if c:
        new_body = new_body.replace(a, b)
        n += c
print("sleep replacements:", n)

c14 = new_body.count("range(14)")
if c14:
    new_body = new_body.replace("range(14)", "range(40)")
print("range(14)->range(40):", c14)

if new_body != old_body:
    out = "\n".join(lines[:top - 1] + new_body.split("\n") + lines[bot:]) + "\n"
    compile(out, "tg.py", "exec")
    print("COMPILE_OK")
    print("\n".join(difflib.unified_diff(
        old_body.split("\n"), new_body.split("\n"), "old", "new", lineterm="", n=2)))
    P.write_text(out, encoding="utf-8")
    print("WRITTEN")
else:
    print("no change")
