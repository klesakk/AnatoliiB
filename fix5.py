import os, re

if os.path.exists(".env"):
    env = open(".env", encoding="utf-8-sig").read()
    if "MODERATORS=" not in env:
        mm = re.search(r"^ADMIN_ID=(\d+)", env, re.M)
        admin = mm.group(1) if mm else ""
        with open(".env", "a", encoding="utf-8", newline="\n") as f:
            f.write("\nMODERATORS=" + admin + "\n")
        print("MODERATORS добавлен в .env:", admin)

p = "tg.py"
s = open(p, encoding="utf-8").read()

anchor = 'ADMIN_ID = int(os.environ.get("ADMIN_ID", "0"))'
if "MODERATORS = [" not in s:
    add = (
        anchor + "\n"
        'MODERATORS = [int(x) for x in os.environ.get("MODERATORS", "").replace(" ", "").split(",") if x.strip().isdigit()]\n'
        "if ADMIN_ID and ADMIN_ID not in MODERATORS:\n"
        "    MODERATORS.insert(0, ADMIN_ID)"
    )
    s = s.replace(anchor, add, 1)

s = s.replace("уйдёт владельцу бота", "уйдёт модераторам")

start_mark = "    await state.clear()\n    if ADMIN_ID:\n        uname = "
i = s.find(start_mark)
if i >= 0:
    j = s.find("отправлено, ответим в чат", i)
    j = s.find("\n", j) + 1
    new = (
        "    await state.clear()\n"
        '    uname = f"@{m.from_user.username}" if m.from_user.username else "—"\n'
        "    body = (f\"{em('help','🆘')} <b>SOS</b>\\n{DIV}\\n\"\n"
        "            f\"от: <code>{uid}</code> {uname}\\n{DIV}\\n\"\n"
        "            f\"{esc(m.text or '')[:900]}\")\n"
        "    for mid in MODERATORS:\n"
        "        await _safe_send(m.bot, mid, body)\n"
        '    note = "отправлено модераторам" if MODERATORS else "модераторы не заданы"\n'
        "    await screen_main(m.bot, uid, m.chat.id, f\"{em('check','✅')} {note}\")\n"
    )
    s = s[:i] + new + s[j:]

mods = '''@dp.message(Command("mods"))
async def cmd_mods(m: Message):
    if not is_admin(m.from_user.id):
        return
    parts = (m.text or "").split()
    if len(parts) < 3:
        await m.answer("модераторы: " + (", ".join(str(x) for x in MODERATORS) or "нет"))
        return
    op, val = parts[1], parts[2]
    if not val.isdigit():
        await m.answer("формат: /mods add 123456789 | /mods del 123456789")
        return
    uid = int(val)
    if op == "add" and uid not in MODERATORS:
        MODERATORS.append(uid)
    elif op == "del" and uid in MODERATORS:
        MODERATORS.remove(uid)
    else:
        await m.answer("add или del")
        return
    lines = open(".env", encoding="utf-8-sig").read().split("\\n")
    lines = [l for l in lines if not l.startswith("MODERATORS=")]
    lines.append("MODERATORS=" + ",".join(str(x) for x in MODERATORS))
    open(".env", "w", encoding="utf-8", newline="\\n").write("\\n".join(lines))
    await m.answer("список: " + ", ".join(str(x) for x in MODERATORS))


'''
mark = '@dp.message(Command("stats"))'
if "def cmd_mods" not in s:
    s = s.replace(mark, mods + mark, 1)

open(p, "w", encoding="utf-8", newline="\n").write(s)
print("готово")
