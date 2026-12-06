C = "services/chart.py"
R = "services/positions.py"
s = open(C, encoding="utf-8").read()
r = open(R, encoding="utf-8").read()


def one(buf, a, b, n=1):
    assert buf.count(a) == n, (buf.count(a), a[:60])
    return buf.replace(a, b)


s = one(s, '            out.append({"o": chunk[0]["o"], "h": max(c["h"] for c in chunk),\n'
           '                        "l": min(c["l"] for c in chunk), "c": chunk[-1]["c"]})',
        '            out.append({"t": chunk[0].get("t") or 0, "o": chunk[0]["o"],\n'
        '                        "h": max(c["h"] for c in chunk),\n'
        '                        "l": min(c["l"] for c in chunk), "c": chunk[-1]["c"]})')

s = one(s, '                    out.append({"o": float(x[1]), "h": float(x[2]),\n'
           '                                "l": float(x[3]), "c": float(x[4])})',
        '                    out.append({"t": int(float(x[0])), "o": float(x[1]),\n'
        '                                "h": float(x[2]), "l": float(x[3]),\n'
        '                                "c": float(x[4])})')

s = one(s, '        out.append({"o": o, "h": h, "l": l, "c": c})',
        '        out.append({"t": b, "o": o, "h": h, "l": l, "c": c})')

r = one(r, '    return [{"o": v[0], "h": v[1], "l": v[2], "c": v[3]} for _, v in sorted(buckets.items())]',
        '    return [{"t": k, "o": v[0], "h": v[1], "l": v[2], "c": v[3]}\n'
        '            for k, v in sorted(buckets.items())]')

DENS = '''
def _densify(data: list, tf: str, limit: int) -> list:
    step = _SECS.get(tf, 900)
    out = []
    for c in data:
        t = int(c.get("t") or 0)
        if out and t:
            pt = int(out[-1].get("t") or 0)
            if pt:
                gap = (t - pt) // step
                if 1 < gap <= 240:
                    pc = float(out[-1]["c"])
                    for g in range(1, int(gap)):
                        out.append({"t": pt + g * step, "o": pc, "h": pc, "l": pc, "c": pc})
        out.append(c)
    return out[-limit:]


def _samples('''

s = one(s, "def _samples(", DENS)

s = one(s, "    if disk and len(disk) > len(data):\n        data = disk\n    if not data:",
        "    if disk and len(disk) > len(data):\n        data = disk\n"
        "    if data:\n        data = _densify(data, tf, limit)\n    if not data:")

open(C, "w", encoding="utf-8").write(s)
open(R, "w", encoding="utf-8").write(r)
import py_compile
py_compile.compile(C, doraise=True)
py_compile.compile(R, doraise=True)
print("okdens")
