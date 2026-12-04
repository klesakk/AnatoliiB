import pathlib
P = pathlib.Path("tg.py")
s = P.read_text(encoding="utf-8")

a = '''        info = {"lo24": m["lo24"], "hi24": m["hi24"], "vol24": m["ex"].get("vol24"),
                "liq": m["ex"].get("liq"), "mcap": m["ex"].get("mcap"),
                "holders": m["holders"], "dist": dist}'''
assert s.count(a) == 1, "info1"
s = s.replace(a, '''        info = {"lo24": m["lo24"], "hi24": m["hi24"], "vol24": m["ex"].get("vol24"),
                "liq": m["ex"].get("liq"), "mcap": m["ex"].get("mcap"),
                "holders": m["holders"], "dist": dist,
                "tax": m.get("tax") or 0, "liq_ton": m.get("liq_ton") or 0,
                "out25": m.get("out25") or 0, "out50": m.get("out50") or 0,
                "out100": m.get("out100") or 0}''')

b = '''                info = {"lo24": m["lo24"], "hi24": m["hi24"], "vol24": m["ex"].get("vol24"),
                        "liq": m["ex"].get("liq"), "mcap": m["ex"].get("mcap"),
                        "holders": m["holders"], "dist": dist}'''
assert s.count(b) == 1, "info2"
s = s.replace(b, '''                info = {"lo24": m["lo24"], "hi24": m["hi24"], "vol24": m["ex"].get("vol24"),
                        "liq": m["ex"].get("liq"), "mcap": m["ex"].get("mcap"),
                        "holders": m["holders"], "dist": dist,
                        "tax": m.get("tax") or 0, "liq_ton": m.get("liq_ton") or 0,
                        "out25": m.get("out25") or 0, "out50": m.get("out50") or 0,
                        "out100": m.get("out100") or 0}''')

assert s.count("w=1000, h=760") == 2, "h"
s = s.replace("w=1000, h=760", "w=1000, h=1180")
P.write_text(s, encoding="utf-8")
print("ok")
