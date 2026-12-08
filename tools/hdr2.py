"""Merge the duplicate headers keyword in tokeninfo.

Run: ./.venv/bin/python tools/hdr2.py
"""
import io

P = "services/tokeninfo.py"
s = io.open(P, encoding="utf-8").read()
n = 0
for t in ("6", "8", "10"):
    a = ', headers={"Accept": "application/json"}, timeout=%s, headers=ton._hdr())' % t
    b = ', headers={"Accept": "application/json", **ton._hdr()}, timeout=%s)' % t
    n += s.count(a)
    s = s.replace(a, b)
assert n > 0, "nothing merged"
io.open(P, "w", encoding="utf-8").write(s)
print("merged", n)
