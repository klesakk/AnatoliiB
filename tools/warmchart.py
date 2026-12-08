#!/usr/bin/env python3
"""Прогрев модели и шрифтов графика на старте."""
import pathlib, subprocess

P = pathlib.Path("tg.py")
PY = "./.venv/bin/python"
src = P.read_text(encoding="utf-8")

def sub(old, new, tag):
    global src
    if new in src:
        print("уже есть:", tag); return
    n = src.count(old)
    assert n == 1, "якорь %s: count=%d" % (tag, n)
    src = src.replace(old, new, 1)
    print("вставлено:", tag)

sub('async def main():',
'''def _warm_chart() -> None:
    try:
        CH._model()
        for _s in (11, 13, 16, 17, 30):
            CH._f(_s)
    except Exception:
        pass


async def main():''',
"функция прогрева")

sub('    asyncio.create_task(asyncio.to_thread(TI.warm))',
'''    asyncio.create_task(asyncio.to_thread(TI.warm))
    asyncio.create_task(asyncio.to_thread(_warm_chart))''',
"вызов прогрева")

P.write_text(src, encoding="utf-8")
subprocess.run([PY, "-m", "py_compile", "tg.py"], check=True)
print("py_compile ok")
