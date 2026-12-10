p = "services/ton_trading.py"
lines = open(p).read().split("\n")
old = lines[951:960]
assert old[0] == "    got = 0", old[0]
assert old[8] == "            break", old[8]
new = '''    got = 0
    left = False
    for _j in range(12):
        time.sleep(0.6 if _j < 6 else 1.2)
        try:
            cur = int(ton.balance(row["address"]) * NANO)
        except Exception:
            continue
        if cur < have - 1_000_000:
            left = True
            got = cur - before
        if left and got > 0:
            break'''.split("\n")
lines[951:960] = new
open(p, "w").write("\n".join(lines))
print("patched")
