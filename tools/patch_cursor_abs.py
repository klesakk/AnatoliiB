import pathlib

P = pathlib.Path("services/engines.py")
s = P.read_text(encoding="utf-8")

old = 'CURSOR = os.path.join("data", "copy_cursor.json")'
assert s.count(old) == 1, "cursor path"
s = s.replace(old, '''_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CURSOR = os.path.join(_ROOT, "data", "copy_cursor.json")''')

P.write_text(s, encoding="utf-8")
print("patched cursor abs")
