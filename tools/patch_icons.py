from pathlib import Path

p = Path("services/tokeninfo.py")
s = p.read_text(encoding="utf-8")

anchor = "_F: dict = {}\n"
assert s.count(anchor) == 1, s.count(anchor)
helper = '''_F: dict = {}
_IC: dict = {}


def _icon(mint: str) -> str:
    if mint in _IC:
        return _IC[mint]
    url = ""
    try:
        for a in _assets():
            if a.get("mint") == mint:
                url = a.get("image_url") or ""
                break
    except Exception:
        url = ""
    if not url:
        try:
            r = requests.get("https://api.dexscreener.com/latest/dex/tokens/" + mint, timeout=4)
            if r.status_code == 200:
                for pr in ((r.json() or {}).get("pairs") or []):
                    u = (pr.get("info") or {}).get("imageUrl") or ""
                    if u:
                        url = u
                        break
        except Exception:
            url = ""
    if len(_IC) > 800:
        _IC.clear()
    _IC[mint] = url
    return url
'''
s = s.replace(anchor, helper, 1)
a = '                "icon": "",\n'
assert s.count(a) == 1, s.count(a)
s = s.replace(a, '                "icon": _icon(mint),\n', 1)
p.write_text(s, encoding="utf-8")

p2 = Path("tg.py")
t = p2.read_text(encoding="utf-8")
old = '''        desc = (f"{_ch} \u2022 FDV: {TI.compact(r['fdv'])} \u2022 {r['price']}$ \u2022 LIQ: {TI.compact(r['liq'])} \u2022 "
                f"VOL: {TI.compact(r['vol'])} \u2022 24h: {sign}{r['chg24']:.0f}%")
        body = (f"{em('logo', '\U0001f48e')} <b>{r['symbol']}</b> \u00b7 {esc(r['name'])}\\n"
                f"<code>{r['mint']}</code>\\n"
                f"\u0446\u0435\u043d\u0430: <b>{r['price']}$</b>\\n"
                f"FDV: {TI.compact(r['fdv'])} \u00b7 LIQ: {TI.compact(r['liq'])} \u00b7 VOL: {TI.compact(r['vol'])}\\n"
                f"24\u0447: {sign}{r['chg24']:.0f}%\\n"
                f"<a href=\\"{TI.chart_url(r['mint'], r['pair'])}\\">\u0433\u0440\u0430\u0444\u0438\u043a</a>")'''
new = '''        desc = (f"LP {TI.compact(r['liq'])} \u00b7 FDV {TI.compact(r['fdv'])} \u00b7 "
                f"24h {sign}{r['chg24']:.0f}% \u00b7 {_ch}")
        body = (f"{em('logo', '\U0001f48e')} <b>{r['symbol']}</b> \u00b7 {esc(r['name'])}\\n"
                f"\U0001f4a7 LP <b>${TI.compact(r['liq'])}</b> \u00b7 FDV <b>${TI.compact(r['fdv'])}</b>\\n"
                f"\U0001f4ca 24\u0447 {sign}{r['chg24']:.1f}%\\n"
                f"\U0001f4b0 <b>{r['price']}$</b>\\n"
                f"<a href=\\"{TI.chart_url(r['mint'], r['pair'])}\\">\u0433\u0440\u0430\u0444\u0438\u043a</a>")'''
assert t.count(old) == 1, t.count(old)
t = t.replace(old, new, 1)
t = t.replace('            title=f"{r[\'symbol\']} ({r[\'name\']})",',
              '            title=f"\\u2728 {r[\'symbol\']} \u00b7 {r[\'name\']}",', 1)
p2.write_text(t, encoding="utf-8")
print("written")
