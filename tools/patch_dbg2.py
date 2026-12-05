from pathlib import Path

p = Path("services/engines.py")
s = p.read_text(encoding="utf-8")


def sub(a, b, name):
    global s
    assert s.count(a) == 1, (name, s.count(a))
    s = s.replace(a, b)


sub('''                    if mint in bought:
                        continue''',
    '''                    if mint in bought:
                        print("SKIP bought", mint[:10])
                        continue''', "bought")

sub('''                    if now - born > _age:
                        continue''',
    '''                    if now - born > _age:
                        print("SKIP age", mint[:10], int(now - born))
                        continue''', "age")

sub('''                        if _dx != "hot" and "ston" not in _dx:
                            continue''',
    '''                        if _dx != "hot" and "ston" not in _dx:
                            print("SKIP bd", mint[:10], _dx)
                            continue''', "bd")

sub('''                            if kind == "bad":
                                continue''',
    '''                            if kind == "bad":
                                print("SKIP bad", mint[:10])
                                continue''', "bad")

sub('''                        if _recently_bought(mint):
                            continue
                        jobs = []''',
    '''                        if _recently_bought(mint):
                            print("SKIP recent", mint[:10])
                            continue
                        jobs = []''', "recent")

sub('''                            if liq and liq < int(u.get("min_liq", 300)):
                                continue''',
    '''                            if liq and liq < int(u.get("min_liq", 300)):
                                print("SKIP liq", mint[:10], liq)
                                continue''', "liq")

sub('''                            if await asyncio.to_thread(_has_open, cfg, uid, mint):
                                continue''',
    '''                            if await asyncio.to_thread(_has_open, cfg, uid, mint):
                                print("SKIP open", mint[:10])
                                continue''', "open")

sub('''                            if _cap and await asyncio.to_thread(_open_count, cfg, uid) >= _cap:
                                continue''',
    '''                            if _cap and await asyncio.to_thread(_open_count, cfg, uid) >= _cap:
                                print("SKIP cap", mint[:10])
                                continue''', "cap")

sub('''                            if _amt < 1_000_000:
                                continue''',
    '''                            if _amt < 1_000_000:
                                print("SKIP amt", mint[:10], _amt)
                                continue''', "amt")

p.write_text(s, encoding="utf-8")
print("ok")
