from pathlib import Path
p = Path("services/tokeninfo.py")
s = p.read_text(encoding="utf-8")
a = '''

def search(q: str, limit: int = 8, chain: str = "") -> list:
    q = (q or "").strip()
    if not q:
        return []
    want = "ton" if chain == "ton" else ("solana" if chain == "sol" else "")
    ql = q.lower()
    rows = []
    if want != "solana":
        rows = [x for x in _assets() if ql in (x["symbol"] + " " + x["name"]).lower()]
    if not rows and want != "ton":
        return _search_ds(q, limit, "solana")
    rows.sort(key=lambda x: (_rank(x, q), -x["liq"]))
    return rows[:limit]
'''
assert s.count(a) == 1, s.count(a)
p.write_text(s.replace(a, ""), encoding="utf-8")
print("written")
