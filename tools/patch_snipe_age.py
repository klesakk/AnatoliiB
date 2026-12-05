import pathlib
p = pathlib.Path("/opt/pumprdr/services/engines.py")
s = p.read_text(encoding="utf-8")
a = "                for p in _pools:\n"
assert s.count(a) == 1
s = s.replace(a, '                _age = max([int((v or {}).get("max_age") or 2700)\n'
                 '                            for v in active.values()] or [2700])\n' + a)
b = "                    if now - born > 2700:\n"
assert s.count(b) == 1
s = s.replace(b, "                    if now - born > _age:\n")
p.write_text(s, encoding="utf-8")
print("ok")
