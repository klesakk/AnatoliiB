import pathlib

P = pathlib.Path("services/chart.py")
s = P.read_text(encoding="utf-8")
old = "import os\nimport time\nimport requests\n"
assert s.count(old) == 1, "chart imports"
s = s.replace(old, "import io\nimport os\nimport time\nimport requests\n")
P.write_text(s, encoding="utf-8")
print("patched chart io")
