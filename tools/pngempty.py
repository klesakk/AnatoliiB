"""Let png() render on empty data; the padding fills the series.

Run: ./.venv/bin/python tools/pngempty.py
"""
import io

P = "services/chart.py"
s = io.open(P, encoding="utf-8").read()

old = '''def png(data: list, mint: str, tf: str, meta: dict | None = None, w: int = 1000, h: int = 620) -> str:
    if not data:
        return ""
'''
assert s.count(old) == 1, "guard: %d" % s.count(old)

new = '''def png(data: list, mint: str, tf: str, meta: dict | None = None, w: int = 1000, h: int = 620) -> str:
    if data is None:
        data = []
'''
s = s.replace(old, new)
io.open(P, "w", encoding="utf-8").write(s)
print("ok")
