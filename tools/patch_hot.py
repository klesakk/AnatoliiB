from pathlib import Path

p = Path("services/engines.py")
s = p.read_text(encoding="utf-8")


def sub(a, b, name):
    global s
    assert s.count(a) == 1, (name, s.count(a))
    s = s.replace(a, b)


sub('''                if any(isinstance(x, dict) and x.get("on", 1) for x in (_it or [])):
                    active[_u] = {"amount": 10_000_000, "min_liq": 300,
                                  "mode": "fix", "pct": 5, "max_open": 0}''',
    '''                if any(isinstance(x, dict) and x.get("on", 1) for x in (_it or [])):
                    _u0 = data.get(str(_u)) or {}
                    active[_u] = {
                        "amount": int(_u0.get("amount") or 10_000_000),
                        "min_liq": int(_u0.get("min_liq") or 300),
                        "mode": _u0.get("mode") or "fix",
                        "pct": int(_u0.get("pct") or 5),
                        "max_open": int(_u0.get("max_open") or 0),
                        "max_age": int(_u0.get("max_age") or 1800)}''',
    "inherit")

sub('''                        _pools.insert(0, {"mint": _hm, "liq": 0,
                                          "born": HOTS.get(_hm) or _n0, "dex": ""})''',
    '''                        _pools.insert(0, {"mint": _hm, "liq": 0,
                                          "born": HOTS.get(_hm) or _n0,
                                          "dex": "hot"})''',
    "dex hot")

sub('''                    except Exception:
                        _dx = (p.get("dex") or "")
                        if "ston" not in _dx:
                            continue''',
    '''                    except Exception:
                        _dx = (p.get("dex") or "")
                        if _dx != "hot" and "ston" not in _dx:
                            continue''',
    "allow hot")

sub('''                            if mnt in HOTS:
                                continue
                            HOTS[mnt] = time.time()
                            HOT[mnt] = time.time() + 240''',
    '''                            if mnt in HOTS:
                                continue
                            _ts = float(e.get("timestamp") or 0) or time.time()
                            HOTS[mnt] = _ts
                            HOT[mnt] = time.time() + 240''',
    "born ts")

p.write_text(s, encoding="utf-8")
print("ok")
