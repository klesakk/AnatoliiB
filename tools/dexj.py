"""Parse jetton_internal_transfer amounts (var_uint dict) in _dex_candles.

Run: ./.venv/bin/python tools/dexj.py
"""
import io

P = "services/chart.py"
s = io.open(P, encoding="utf-8").read()

a = '''            if din.get("@type") == "jetton_transfer":
                jin = int(din.get("amount") or 0)
'''
assert s.count(a) == 1, "in: %d" % s.count(a)
s = s.replace(a, '''            if din.get("@type") in ("jetton_transfer", "jetton_internal_transfer"):
                _a = din.get("amount")
                jin = int(_a.get("value") or 0) if isinstance(_a, dict) else int(_a or 0)
''')

b = '''                if d.get("@type") == "jetton_transfer" and not jout:
                    jout = int(d.get("amount") or 0)
'''
assert s.count(b) == 1, "out: %d" % s.count(b)
s = s.replace(b, '''                if d.get("@type") in ("jetton_transfer", "jetton_internal_transfer") and not jout:
                    _a = d.get("amount")
                    jout = int(_a.get("value") or 0) if isinstance(_a, dict) else int(_a or 0)
''')

io.open(P, "w", encoding="utf-8").write(s)
print("ok")
