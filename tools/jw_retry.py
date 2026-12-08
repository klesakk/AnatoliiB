#!/usr/bin/env python3
"""jetton_wallet: три попытки без кэша вместо одной."""
import pathlib, subprocess

P = pathlib.Path("services/ton_trading.py")
PY = "./.venv/bin/python"
src = P.read_text(encoding="utf-8")
old = '''def jetton_wallet(owner, jetton):
    d = ton._get(f"/v2/accounts/{ton.raw(owner)}/jettons/{ton.raw(jetton)}", ttl=5)
    a = (d or {}).get("address") or ((d or {}).get("wallet_address") or {}).get("address")
    if not a:
        raise SwapError("jetton-кошелёк не найден")
    return Address(a).to_str()'''
new = '''def jetton_wallet(owner, jetton):
    for i in range(3):
        d = ton._get(f"/v2/accounts/{ton.raw(owner)}/jettons/{ton.raw(jetton)}", ttl=0)
        a = (d or {}).get("address") or ((d or {}).get("wallet_address") or {}).get("address")
        if a:
            return Address(a).to_str()
        time.sleep(0.5)
    raise SwapError("jetton-кошелёк не найден")'''
assert new not in src, "уже есть"
assert src.count(old) == 1, "якорь: %d" % src.count(old)
P.write_text(src.replace(old, new, 1), encoding="utf-8")
print("вставлено: повторы jetton_wallet")
subprocess.run([PY, "-m", "py_compile", "services/ton_trading.py"], check=True)
print("py_compile ok")
