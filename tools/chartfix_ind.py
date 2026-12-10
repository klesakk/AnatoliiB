"""Re-indent the inserted candle block into the surrounding try body."""
p = "/opt/pumprdr/tg.py"
L = open(p).read().split("\n")
i = L.index("        async def _src(fn, *a):")
j = L.index("            if not data and spent and tok:", i)
assert i < j, (i, j)
assert L[i - 1] == "        try:", L[i - 1]
for k in range(i, j):
    if L[k].strip():
        L[k] = "    " + L[k]
open(p, "w").write("\n".join(L))
print("reindented", i + 1, j + 1)
