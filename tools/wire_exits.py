import pathlib

P = pathlib.Path("tg.py")
s = P.read_text(encoding="utf-8")
if "exits_loop" in s:
    print("already wired")
    raise SystemExit(0)

cand = "import services.engines as engines\n"
assert s.count(cand) >= 1, "нет импорта engines"
s = s.replace(cand, cand + "import services.exits_loop as exits_loop\n", 1)

old = "    asyncio.create_task(engines.copy_loop(bot, cfg, SLIP))\n"
assert s.count(old) == 1, "copy_loop task"
s = s.replace(old, old + "    asyncio.create_task(exits_loop.manage_loop(bot, cfg))\n")

P.write_text(s, encoding="utf-8")
print("wired")
