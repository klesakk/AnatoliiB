import pathlib
p = pathlib.Path("tg.py"); s = p.read_text(encoding="utf-8")
def r(a, b):
    global s
    assert s.count(a) == 1, (a[:45], s.count(a))
    s = s.replace(a, b, 1)

r('    kb = back_btn(uid) + [[Btn("Меню", "m:main", "home")]]',
  '''    def _hist():
        c = _conn()
        try:
            c.execute("CREATE TABLE IF NOT EXISTS ai_history (id INTEGER PRIMARY KEY AUTOINCREMENT,"
                      " telegram_id INTEGER, q TEXT, a TEXT, ts INTEGER)")
            rows = [dict(x) for x in c.execute(
                "SELECT q, a FROM ai_history WHERE telegram_id = ? ORDER BY id DESC LIMIT 8",
                (uid,))]
            return list(reversed(rows))
        finally:
            c.close()

    def _remember(a):
        c = _conn()
        try:
            c.execute("INSERT INTO ai_history (telegram_id, q, a, ts) VALUES (?,?,?,?)",
                      (uid, q[:500], (a or "")[:800], int(time.time())))
            c.execute("DELETE FROM ai_history WHERE telegram_id = ? AND id NOT IN"
                      " (SELECT id FROM ai_history WHERE telegram_id = ? ORDER BY id DESC LIMIT 30)",
                      (uid, uid))
            c.commit()
        finally:
            c.close()

    kb = back_btn(uid) + [[Btn("Меню", "m:main", "home")]]''')

r("        answer = await asyncio.to_thread(AI.ask, q, ctx, lang_of(uid))",
  "        hist = await asyncio.to_thread(_hist)\n"
  "        answer = await asyncio.to_thread(AI.ask, q, ctx, lang_of(uid), hist)")

r('''                 InlineKeyboardMarkup(inline_keyboard=kb))


if __name__ == "__main__":''',
  '''                 InlineKeyboardMarkup(inline_keyboard=kb))
    await asyncio.to_thread(_remember, answer)


if __name__ == "__main__":''')

p.write_text(s, encoding="utf-8")
print("ok")
