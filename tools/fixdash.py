import pathlib
c = pathlib.Path("services/chart.py"); s = c.read_text(encoding="utf-8")
def r(a, b):
    global s
    assert s.count(a) == 1, (a[:40], s.count(a))
    s = s.replace(a, b, 1)
r('        bw = max(4.0, min(step * 0.66, 26))', '        bw = max(5.0, min(step * 0.72, 30))')
r('''            if c.get("f"):
                od.line([(cx - bw / 2, y(c["c"])), (cx + bw / 2, y(c["c"]))],
                        fill=(96, 108, 126, 190), width=3)
                continue''',
  '''            if c.get("f"):
                _fy = y(c["c"])
                od.rectangle([cx - bw * 0.28, _fy - 1.5, cx + bw * 0.28, _fy + 1.5],
                             fill=(92, 104, 122, 165))
                continue''')
c.write_text(s, encoding="utf-8")
print("dashes ok")
