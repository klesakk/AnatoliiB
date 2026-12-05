from pathlib import Path
p = Path("services/tokeninfo.py")
s = p.read_text(encoding="utf-8")

def sub(a, b, name, cnt=1):
    global s
    assert s.count(a) == cnt, (name, s.count(a))
    s = s.replace(a, b)

sub("requests.get(GT_SEARCH.format(quote(q), net), headers=GTH, timeout=6)",
    "requests.get(GT_SEARCH.format(quote(q), net), headers=GTH, timeout=3)", "gt timeout")
sub('"https://api.dexscreener.com/latest/dex/tokens/" + mint, timeout=4',
    '"https://api.dexscreener.com/latest/dex/tokens/" + mint, timeout=2.5', "ds timeout")

sub('def search(q: str, limit: int = 8, chain: str = "") -> list:',
'''_SR: dict = {}


def search(q: str, limit: int = 8, chain: str = "") -> list:
    key = ((q or "").strip().lower(), chain, limit)
    hit = _SR.get(key)
    if hit and _t.time() - hit[0] < 15:
        return hit[1]
    r = _search(q, limit, chain)
    if len(_SR) > 300:
        _SR.clear()
    _SR[key] = (_t.time(), r)
    return r


def _search(q: str, limit: int = 8, chain: str = "") -> list:''', "cache wrapper")
p.write_text(s, encoding="utf-8")
print("written")
