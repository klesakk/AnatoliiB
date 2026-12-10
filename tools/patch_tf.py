p = "/opt/pumprdr/tg.py"
s = open(p).read()

a = '''    _ck = "c:%d" % pid'''
assert s.count(a) == 1
s = s.replace(a, '''    _ck = "c:%d:%s" % (pid, locals().get("tf", ""))''')

a = '''                        if len(_d2) > len(data):
                            data = _d2
                        if len(data) >= 12:
                            break'''
assert s.count(a) == 1
s = s.replace(a, '''                        _k2 = max(1, int(CH._SECS.get(tf, 900) / CH._SECS.get(_alt, 60)))
                        if _d2 and _k2 > 1:
                            _d2 = CH._agg(_d2, _k2)
                        if len(_d2) > len(data):
                            data = _d2
                        if len(data) >= 12:
                            break''')
open(p, "w").write(s)
print("patched")
