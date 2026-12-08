#!/usr/bin/env python3
"""tg.py: сброс кэша has_wallet при привязке и удалении кошелька."""
import pathlib, subprocess

P = pathlib.Path("tg.py")
PY = "./.venv/bin/python"
src = P.read_text(encoding="utf-8")

def sub(old, new, tag):
    global src
    if new in src:
        print("уже есть:", tag)
        return
    n = src.count(old)
    assert n == 1, "якорь %s: count=%d" % (tag, n)
    src = src.replace(old, new)
    print("вставлено:", tag)

sub(
"""    if not wid:
        await screen_main(cb.bot, uid, chat_id, "этот кошелёк уже привязан")
        return
    STATE_DATA.setdefault(uid, {})["wid"] = wid""",
"""    if not wid:
        await screen_main(cb.bot, uid, chat_id, "этот кошелёк уже привязан")
        return
    hw_drop(uid)
    STATE_DATA.setdefault(uid, {})["wid"] = wid""",
"import(callback)")

sub(
"""        await screen_main(m.bot, uid, chat_id, "ℹ️ Этот кошелёк уже привязан")
        return

    if chain == "ton":""",
"""        await screen_main(m.bot, uid, chat_id, "ℹ️ Этот кошелёк уже привязан")
        return

    hw_drop(uid)
    if chain == "ton":""",
"import(phrase)")

sub(
"""        note = "кошелёк отвязан\"""",
"""        hw_drop(cb.from_user.id)
        note = "кошелёк отвязан\"""",
"delete")

P.write_text(src, encoding="utf-8")
subprocess.run([PY, "-m", "py_compile", "tg.py"], check=True)
print("py_compile ok")
