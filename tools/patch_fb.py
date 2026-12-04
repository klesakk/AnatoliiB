import pathlib
P = pathlib.Path("services/engines.py")
s = P.read_text(encoding="utf-8")
old = '''                if omni:
                    try:
                        r = TT.buy_omni(c, cfg, w["id"], mint, amt, slip)
                    except Exception as e:
                        return ("skip", "omni: " + ((str(e) or repr(e))[:60]))
                else:
                    r = TT.buy(c, cfg, w["id"], mint, amt, slip)'''
assert s.count(old) == 1, "omni branch"
s = s.replace(old, '''                if omni:
                    try:
                        r = TT.buy_omni(c, cfg, w["id"], mint, amt, slip)
                    except Exception as e:
                        why = (str(e) or repr(e))[:60]
                        print("omni fail, ston fallback", mint[:10], why, flush=True)
                        try:
                            r = TT.buy(c, cfg, w["id"], mint, amt, slip)
                        except Exception as e2:
                            return ("skip", "omni: %s / ston: %s"
                                    % (why, (str(e2) or repr(e2))[:50]))
                else:
                    r = TT.buy(c, cfg, w["id"], mint, amt, slip)''')
P.write_text(s, encoding="utf-8")
print("patched fallback")
