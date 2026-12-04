import pathlib
P = pathlib.Path("services/chart.py")
s = P.read_text(encoding="utf-8")
i1 = s.index("def pos_chart(")
i2 = s.index("def pos_chart(", i1 + 1)
j = s.index("def _hms(", i2)
new = '''def pos_chart(data, entry: float, cur: float, sym: str, tf: str = "15", pnl: float = 0.0,
              spent: float = 0.0, worth: float = 0.0, w: int = 1000, h: int = 1180,
              info: dict = None, tz: int = 180, tokens: float = 0.0) -> str:
    """График позиции тем же рендером, что и карточка позиции."""
    closes = [float(c["c"]) for c in (data or []) if isinstance(c, dict) and c.get("c")]
    lbl = {"5": "5м", "15": "15м", "60": "1ч", "240": "6ч"}.get(tf, str(tf) + "м")
    inf = dict(info or {})
    return pos_png(pnl, spent, tokens, "TON", sym, "",
                   name=lbl, entry_px=entry, price_px=cur, chart=closes,
                   dur=inf.pop("dur", ""), info=inf, worth=worth, tz=tz,
                   w=1000, h=1180)


'''
s = s[:i2] + new + s[j:]
P.write_text(s, encoding="utf-8")
print("wrapped")
