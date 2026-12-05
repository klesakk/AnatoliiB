from pathlib import Path

p = Path("services/engines.py")
s = p.read_text(encoding="utf-8")


def sub(a, b, name):
    global s
    assert s.count(a) == 1, (name, s.count(a))
    s = s.replace(a, b)


sub('''                    except Exception:
                        continue
                    for e in (d or {}).get("events") or []:''',
    '''                    except Exception as _e:
                        print("dep fail", a[:10], _e)
                        continue
                    print("dep", a[:10], "events", len((d or {}).get("events") or []))
                    for e in (d or {}).get("events") or []:''',
    "dep dbg")

sub('''                for p in _pools:
                    mint = p["mint"]
                    now = time.time()''',
    '''                print("snipe pools", len(_pools), "hot", len(HOT), "act", list(active))
                for p in _pools:
                    mint = p["mint"]
                    now = time.time()''',
    "snipe dbg")

p.write_text(s, encoding="utf-8")
print("ok")
