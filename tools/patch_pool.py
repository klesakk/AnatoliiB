from pathlib import Path
p = Path("services/chart.py")
s = p.read_text(encoding="utf-8")
a = '''                data = (r.json() or {}).get("data") or []
                if data:
                    out = ((data[0].get("attributes") or {}).get("address")) or ""'''
b = '''                data = (r.json() or {}).get("data") or []
                if data:
                    def _lq(it):
                        try:
                            return float((it.get("attributes") or {}).get("reserve_in_usd") or 0)
                        except Exception:
                            return 0.0
                    data.sort(key=_lq, reverse=True)
                    out = ((data[0].get("attributes") or {}).get("address")) or ""'''
assert s.count(a) == 1, s.count(a)
p.write_text(s.replace(a, b), encoding="utf-8")
print("written")
