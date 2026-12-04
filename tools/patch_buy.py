import pathlib
P = pathlib.Path("services/ton_trading.py")
s = P.read_text(encoding="utf-8")
old = '''    min_out = 1
    try:
        rt = requests.get("https://tonapi.io/v2/rates",
                          params={"tokens": mint, "currencies": "ton"}, timeout=6).json()
        px = ((((rt.get("rates") or {}).get(mint) or {}).get("prices") or {}).get("TON"))
        dec = 9
        try:
            jm = requests.get("https://tonapi.io/v2/jettons/%s" % mint, timeout=6).json()
            dec = int(((jm.get("metadata") or {}).get("decimals")) or 9)
        except Exception:
            pass
        if px and float(px) > 0:
            min_out = max(1, int((int(nano) / NANO) / float(px) * (10 ** dec) * 0.9))
    except Exception:
        pass'''
assert s.count(old) == 1, "min_out"
s = s.replace(old, '''    min_out = 1
    try:
        d = bonding_data(mint)
        x, y = int(d[1]), int(d[3])
        if x > 0 and y > 0:
            gross = y * int(nano) // (x + int(nano))
            slip = max(150, int(slip_bps or 0))
            min_out = max(1, gross * (10000 - slip) // 10000)
    except Exception:
        pass''')
P.write_text(s, encoding="utf-8")
print("patched min_out")
