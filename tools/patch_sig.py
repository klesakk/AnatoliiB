import pathlib
P = pathlib.Path("services/chart.py")
s = P.read_text(encoding="utf-8")
old = '''def pos_chart(data, entry: float, cur: float, sym: str, tf: str = "15", pnl: float = 0.0,
              spent: float = 0.0, worth: float = 0.0, w: int = 1000, h: int = 760,'''
assert s.count(old) == 1, "sig"
s = s.replace(old, '''def pos_chart(data, entry: float, cur: float, sym: str, tf: str = "15", pnl: float = 0.0,
              spent: float = 0.0, worth: float = 0.0, w: int = 1000, h: int = 760,
              sig: str = "",''')
P.write_text(s, encoding="utf-8")
print("sig ok")
