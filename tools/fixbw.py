import pathlib
c = pathlib.Path("services/chart.py"); q = c.read_text(encoding="utf-8")
def r(a, b):
    global q
    assert q.count(a) == 1, (a[:45], q.count(a))
    q = q.replace(a, b, 1)
r('        bw = max(3.0, min(step * 0.7, 26))', '        bw = max(3.0, min(step * 0.7, 34))')
r('        bw = max(3.0, min(step * 0.72, 24))', '        bw = max(3.0, min(step * 0.72, 40))')
c.write_text(q, encoding="utf-8")
print("chart ok")
