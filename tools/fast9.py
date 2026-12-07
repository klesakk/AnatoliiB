import pathlib
p = pathlib.Path("tg.py"); s = p.read_text(encoding="utf-8")
def r(a, b):
    global s
    assert s.count(a) == 1, (a[:45], s.count(a))
    s = s.replace(a, b, 1)
r('    asyncio.create_task(exits_loop.manage_loop(bot, cfg))',
  '    # asyncio.create_task(exits_loop.manage_loop(bot, cfg))  # дублирует monitor')
r('async def monitor(bot: Bot):', '''def _rec_px(row, pnl: float) -> None:
    try:
        ent = float(row.get("entry_price") or 0)
        if ent <= 0:
            return
        c = _conn()
        try:
            Pos.record_price(c, row["mint"], ent * (1 + pnl / 100))
            c.commit()
        finally:
            c.close()
    except Exception:
        pass


async def monitor(bot: Bot):''')
r('''                for r, pnl in zip(rows, _pnls):
                    if pnl is None:
                        continue''',
  '''                for r, pnl in zip(rows, _pnls):
                    if pnl is None:
                        continue
                    if r.get("chain") == "ton":
                        await asyncio.to_thread(_rec_px, r, pnl)''')
p.write_text(s, encoding="utf-8")
print("ok")
