import pathlib
P = pathlib.Path("tg.py")
s = P.read_text(encoding="utf-8")
old = '''                if len(_s) > len(data):
                    data = _s
            if data:'''
assert s.count(old) == 1, "chart fallback"
s = s.replace(old, '''                if len(_s) > len(data):
                    data = _s
            if not data and m["px"] and m["entry"]:
                data = [{"o": m["entry"], "h": m["entry"], "l": m["entry"], "c": m["entry"]},
                        {"o": m["entry"], "h": m["px"], "l": m["px"], "c": m["px"]}]
            if data:''')
old = '''            if len(_s) > len(data):
                data = _s
        if not data:
            return'''
assert s.count(old) == 1, "warm fallback"
s = s.replace(old, '''            if len(_s) > len(data):
                data = _s
        if not data and m["px"] and m["entry"]:
            data = [{"o": m["entry"], "h": m["entry"], "l": m["entry"], "c": m["entry"]},
                    {"o": m["entry"], "h": m["px"], "l": m["px"], "c": m["px"]}]
        if not data:
            return''')
P.write_text(s, encoding="utf-8")
print("patched line")
