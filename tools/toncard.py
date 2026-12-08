#!/usr/bin/env python3
"""TON: тексты и ссылки, проверка админа/чёрного списка/концентрации, причины на danger."""
import pathlib, subprocess

TG = pathlib.Path("tg.py")
TI = pathlib.Path("services/tokeninfo.py")
PY = "./.venv/bin/python"
tg = TG.read_text(encoding="utf-8")
ti = TI.read_text(encoding="utf-8")

def sub(buf, old, new, tag):
    if new in buf:
        print("уже есть:", tag); return buf
    n = buf.count(old)
    assert n == 1, "якорь %s: count=%d" % (tag, n)
    print("вставлено:", tag)
    return buf.replace(old, new)

tg = sub(tg,
'''        rows[0].append(Btn("обзор", url=f"https://solscan.io/token/{mint}"))
        rows[0].append(Btn("pump", url=f"https://pump.fun/coin/{mint}"))''',
'''        rows[0].append(Btn("обзор", url=f"https://solscan.io/token/{mint}"))''',
"кнопка pump")

tg = sub(tg,
'''                 "<i>Кошелёк не нужен. Работает и ссылка pump.fun.</i>", kb_cancel())''',
'''                 "<i>Кошелёк не нужен. Работает и ссылка tonviewer.</i>", kb_cancel())''',
"текст поиска")

tg = sub(tg,
'''                 "<i>Подойдёт и ссылка pump.fun: адрес вытащу сам.</i>", kb_cancel())''',
'''                 "<i>Подойдёт и ссылка tonviewer: адрес вытащу сам.</i>", kb_cancel())''',
"текст покупки")

tg = sub(tg,
'''                     "Нужен адрес токена (32–44 символа) или ссылка pump.fun.", kb_cancel())''',
'''                     "Нужен адрес TON-токена (48 символов) или ссылка tonviewer.", kb_cancel())''',
"текст ошибки адреса")

tg = sub(tg,
'''    else:
        lines.append(f"{em('cross','❌')} <b>Опасно</b>")''',
'''    else:
        lines.append(f"{em('cross','❌')} <b>Опасно</b>")
        for w in warns[:4]:
            lines.append(f"• {esc(L(w))}")''',
"причины на danger")

ti = sub(ti,
'''def _fetch_ton(addr: str) -> dict:
    out = {"pair": None, "rug": {}, "holders": None, "top10": None,
           "lp_locked": None, "authorities": []}''',
'''def _fetch_ton(addr: str) -> dict:
    out = {"pair": None, "rug": {}, "holders": None, "top10": None,
           "lp_locked": None, "authorities": [], "verification": ""}''',
"ключ verification")

ti = sub(ti,
'''    if (meta.get("admin") or {}).get("address"):
        out["authorities"].append("админ")''',
'''    if (meta.get("admin") or {}).get("address"):
        out["authorities"].append("админ")
    try:
        out["verification"] = (meta.get("verification") or "").lower()
        if int(meta.get("holders_count") or 0) > 20:
            hd = requests.get(f"{TONA}/v2/jettons/{addr}/holders",
                              params={"limit": 10, "offset": 0}, timeout=6)
            if hd.status_code == 200:
                items = (hd.json() or {}).get("addresses") or []
                tot = float(meta.get("total_supply") or 0)
                top = sum(float(i.get("balance") or 0) for i in items[:10])
                if tot > 0 and top > 0:
                    out["top10"] = min(100.0, top / tot * 100.0)
    except Exception:
        pass''',
"сбор verification/top10")

ti = sub(ti,
'''    for a in info.get("authorities") or []:
        (warns if a == "админ" else dangers).append(f"право {a} активно")
    score = _f(rug.get("score_normalised"))
    liq = _f(((info.get("pair") or {}).get("liquidity") or {}).get("usd"))''',
'''    liq = _f(((info.get("pair") or {}).get("liquidity") or {}).get("usd"))
    thin = bool(liq and liq < 5000)
    if (info.get("verification") or "") == "blacklist":
        dangers.append("токен в чёрном списке tonapi")
    for a in info.get("authorities") or []:
        if a == "админ":
            (dangers if thin else warns).append(f"право {a} активно")
        else:
            dangers.append(f"право {a} активно")
    score = _f(rug.get("score_normalised"))''',
"админ + чёрный список")

ti = sub(ti,
'''    if info.get("top10") is not None and info["top10"] > 40:''',
'''    hc = int(info.get("holders") or 0)
    if info.get("top10") is not None and info["top10"] > (60 if hc < 100 else 40):''',
"порог концентрации")

TG.write_text(tg, encoding="utf-8")
TI.write_text(ti, encoding="utf-8")
for f in ("tg.py", "services/tokeninfo.py"):
    subprocess.run([PY, "-m", "py_compile", f], check=True)
print("py_compile ok")
