from pathlib import Path

p = Path("services/tokeninfo.py")
s = p.read_text(encoding="utf-8")

a = '''def _snapshot_raw(mint: str) -> dict:
    try:
        r = requests.get(DS.format(mint), timeout=6)'''
assert s.count(a) == 1, s.count(a)
b = '''def _snapshot_raw(mint: str) -> dict:
    try:
        if is_ton(mint):
            pr = (_fetch_ton(mint) or {}).get("pair") or {}
            if not pr:
                return {}
            return {"price": _f(pr.get("priceUsd")),
                    "liq": _f((pr.get("liquidity") or {}).get("usd")),
                    "fdv": _f(pr.get("fdv"))}
        r = requests.get(DS.format(mint), timeout=6)'''
s = s.replace(a, b)
p.write_text(s, encoding="utf-8")
print("ok")
