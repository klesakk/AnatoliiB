from pathlib import Path
p = Path("services/tokeninfo.py")
s = p.read_text(encoding="utf-8")
a = "import requests, time\n"
b = "import requests, time\nfrom urllib.parse import quote\n"
assert s.count(a) == 1, s.count(a)
assert "from urllib.parse import quote" not in s
p.write_text(s.replace(a, b), encoding="utf-8")
print("patched")
