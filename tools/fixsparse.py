P = "services/chart.py"
s = open(P, encoding="utf-8").read()


def one(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:60])
    s = s.replace(a, b)


one("    hit = _CACHE.get(key)\n    if hit and not fresh and time.time() - hit[0] < 120:\n        return hit[1]",
    "    hit = _CACHE.get(key)\n    if hit and not fresh:\n"
    "        _ttl = 120 if len(hit[1]) >= 20 else 20\n"
    "        if time.time() - hit[0] < _ttl:\n            return hit[1]")

one("    if not data:\n        return (hit[1] if hit and hit[1] else [])\n    _CACHE[key] = (time.time(), data)\n    return data",
    "    if not data:\n        return (hit[1] if hit and hit[1] else [])\n"
    "    if hit and hit[1] and len(data) < len(hit[1]) and not fresh:\n"
    "        _CACHE[key] = (time.time(), hit[1])\n        return hit[1]\n"
    "    _CACHE[key] = (time.time(), data)\n    return data")

one("            if r.status_code == 429:\n                break",
    "            if r.status_code == 429:\n                time.sleep(0.6)\n                continue")

one("        step = (x1 - x0) / max(1, len(cs) - 1)\n"
    "        bw = max(2, min(11, int(step * 0.62)))\n"
    "        for i2, c in enumerate(cs):\n            cx = x0 + i2 * step",
    "        _n = len(cs)\n"
    "        if _n >= 24:\n            step = (x1 - x0) / max(1, _n - 1)\n"
    "        else:\n            step = min(34.0, (x1 - x0) / max(1, _n - 1))\n"
    "        bw = max(3, min(9, int(step * 0.5)))\n"
    "        for i2, c in enumerate(cs):\n            cx = x1 - (_n - 1 - i2) * step")

one("    thin = n < 5", "    thin = n < 3")

one("        step = (right - left) / n\n        off = step / 2\n        bw = max(1.6, min(step * 0.58, 18))\n"
    "        vmax = max((c.get(\"v\") or 0) for c in data) or 1.0\n        vbot = h - 32\n"
    "        for i2, c in enumerate(data):\n            cx = left + i2 * step + off",
    "        if n >= 24:\n            step = (right - left) / n\n            off = step / 2\n"
    "        else:\n            step = min(38.0, (right - left) / max(1, n))\n            off = 0.0\n"
    "        bw = max(1.6, min(step * 0.55, 18))\n"
    "        vmax = max((c.get(\"v\") or 0) for c in data) or 1.0\n        vbot = h - 32\n"
    "        for i2, c in enumerate(data):\n"
    "            cx = (left + i2 * step + off) if n >= 24 else (right - (n - 1 - i2) * step - step / 2)")

one("            pts.append((left + i2 * step + off, y(sum(seg) / len(seg))))",
    "            _cx = (left + i2 * step + off) if n >= 24 else (right - (n - 1 - i2) * step - step / 2)\n"
    "            pts.append((_cx, y(sum(seg) / len(seg))))")

open(P, "w", encoding="utf-8").write(s)
import py_compile
py_compile.compile(P, doraise=True)
print("oksparse")
