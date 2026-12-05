import re, pathlib

P = pathlib.Path("services/chart.py")
lines = P.read_text(encoding="utf-8").split("\n")

defs = []
for i, l in enumerate(lines):
    m = re.match(r"def (\w+)\(", l)
    if m:
        defs.append((i, m.group(1)))

by_name = {}
for i, n in defs:
    by_name.setdefault(n, []).append(i)

def block(i):
    j = i + 1
    while j < len(lines):
        l = lines[j]
        if l and not l[0].isspace() and not l.startswith("#"):
            break
        j += 1
    return lines[i:j]

kill = []
for n, idx in by_name.items():
    if len(idx) < 2:
        continue
    bodies = [block(i) for i in idx]
    if all(b == bodies[0] for b in bodies):
        for i in idx[:-1]:
            kill.append((i, i + len(block(i))))
        print("dup", n, len(idx))

kill.sort(reverse=True)
for a, b in kill:
    del lines[a:b]

P.write_text("\n".join(lines), encoding="utf-8")
print("removed", len(kill))
