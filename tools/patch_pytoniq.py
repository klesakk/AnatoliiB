import pathlib
P = pathlib.Path(".venv/lib/python3.12/site-packages/pytoniq/liteclient/client.py")
s = P.read_text(encoding="utf-8")
old = '''                request: asyncio.Future = self.tasks.pop(qid)

                result = result.get('answer', {})
                if not request.done():
                    request.set_result(result)'''
assert s.count(old) == 1, "listen pop"
s = s.replace(old, '''                request = self.tasks.pop(qid, None)
                if request is None:
                    continue

                result = result.get('answer', {})
                if not request.done():
                    request.set_result(result)''')
P.write_text(s, encoding="utf-8")
print("patched pytoniq")
