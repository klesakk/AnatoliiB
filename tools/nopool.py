"""Render a chart even when the token has no pool yet.

Run: ./.venv/bin/python tools/nopool.py
"""
import io

P = "tg.py"
s = io.open(P, encoding="utf-8").read()

old = '''                chart = await asyncio.to_thread(CH.png, data, mint, tf, meta)
        except Exception:
'''
assert s.count(old) == 1, "anchor: %d" % s.count(old)

new = '''                chart = await asyncio.to_thread(CH.png, data, mint, tf, meta)
            else:
                _bt = (info.get("pair") or {}).get("baseToken") or {}
                meta = {"sym": _bt.get("symbol") or info.get("symbol") or "?",
                        "chg": "", "chg_up": True, "fdv": "", "liq": "", "vol": "",
                        "txns": "", "h1": "", "h6": "", "price": info.get("price") or 0}
                chart = await asyncio.to_thread(CH.png, [], mint, tf, meta)
        except Exception:
'''
s = s.replace(old, new)
io.open(P, "w", encoding="utf-8").write(s)
print("ok")
