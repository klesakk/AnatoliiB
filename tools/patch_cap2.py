import pathlib
P = pathlib.Path("tg.py")
s = P.read_text(encoding="utf-8")
i = s.index("def chart_caption(m) -> str:")
j = s.index("async def _warm(pid: int")
new = '''def chart_caption(m) -> str:
    _d = Pos.ton_delta(m["spent"], m["worth"])
    _tag = ("🎯 снайп" if m.get("src") == "снайп"
            else "📡 копия" if m.get("src") else "")
    head = f"<b>{m['sym']}/TON</b>" + (f" · {_tag}" if _tag else "")
    return (head + "\\n"
            f"{em('diamond','💎')} <b>{'+' if _d >= 0 else '−'}{sol_str(abs(_d))} TON</b>"
            f" · <b>{m['pnl']:+.2f}%</b>\\n"
            f"<i>обновлено {time.strftime('%H:%M:%S', time.gmtime(time.time() + (m.get('tz') or 180) * 60))}</i>")


'''
s = s[:i] + new + s[j:]
P.write_text(s, encoding="utf-8")
print("caption ok")
