import pathlib
P = pathlib.Path("services/omniston.py")
s = P.read_text(encoding="utf-8")
old = '''                msg = await ws.receive_json(timeout=max(0.5, end - loop.time()))'''
assert s.count(old) == 1, "recv"
s = s.replace(old, '''                try:
                    msg = await ws.receive_json(timeout=max(0.5, end - loop.time()))
                except TimeoutError:
                    break''')
P.write_text(s, encoding="utf-8")
print("patched timeout")
