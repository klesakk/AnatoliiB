"""Send the tonapi auth header on every tonapi call.

Run: ./.venv/bin/python tools/hdr.py
"""
import io

C = "services/chart.py"
s = io.open(C, encoding="utf-8").read()

if "def _hdr()" not in s:
    a = "def _ton_candles("
    assert s.count(a) == 1, "def: %d" % s.count(a)
    H = '''def _hdr() -> dict:
    try:
        from services import ton as _tn
        return _tn._hdr()
    except Exception:
        return {}


'''
    s = s.replace(a, H + a, 1)

pairs = [
    ('params={"tokens": "ton", "currencies": "usd"}, timeout=8)',
     'params={"tokens": "ton", "currencies": "usd"}, timeout=8, headers=_hdr())'),
    ('requests.get("https://tonapi.io/v2/accounts/%s" % addr, timeout=5)',
     'requests.get("https://tonapi.io/v2/accounts/%s" % addr, timeout=5, headers=_hdr())'),
    ("params=prm, timeout=12)", "params=prm, timeout=12, headers=_hdr())"),
]
for a, b in pairs:
    assert s.count(a) == 1, "chart %s: %d" % (a[:24], s.count(a))
    s = s.replace(a, b)
io.open(C, "w", encoding="utf-8").write(s)

T = "services/tokeninfo.py"
t = io.open(T, encoding="utf-8").read()
for a in (", timeout=6)", ", timeout=8)", ", timeout=10)"):
    t = t.replace(a, a[:-1] + ", headers=ton._hdr())")
io.open(T, "w", encoding="utf-8").write(t)
print("ok")
