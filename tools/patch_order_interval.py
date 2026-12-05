from pathlib import Path
p = Path("tg.py")
s = p.read_text(encoding="utf-8")
a = '''async def orders_loop(bot: Bot):
    await asyncio.sleep(40)
    while True:
        try:
            for uid, text in await asyncio.to_thread(_orders_tick):
                await _safe_send(bot, uid, text)
        except Exception:
            pass
        await asyncio.sleep(60)'''
b = '''async def orders_loop(bot: Bot):
    await asyncio.sleep(10)
    while True:
        try:
            for uid, text in await asyncio.to_thread(_orders_tick):
                await _safe_send(bot, uid, text)
        except Exception:
            pass
        await asyncio.sleep(5)'''
assert s.count(a) == 1, s.count(a)
p.write_text(s.replace(a, b), encoding="utf-8")
print("patched")
